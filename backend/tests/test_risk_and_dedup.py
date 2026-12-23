"""Unit tests for risk scoring explainability, unavailable checks, and alert deduplication."""
from datetime import datetime, timezone

from app.models import Alert, Bank, CandidateDomain, Evidence, OfficialDomain, RiskAssessment
from app.modules.alerting import evaluate_and_create_alert
from app.modules.domain_discovery import ingest_candidate_domain
from app.modules.risk_engine import evaluate_risk


def test_risk_scoring_tracks_unavailable_checks(db):
    bank = Bank(name="Apex Bank", country_code="US", aliases=[])
    db.add(bank)
    db.flush()
    db.add(OfficialDomain(bank_id=bank.id, domain="apexbank.example"))
    cand = CandidateDomain(
        normalized_domain="apexbnk-verify.example",
        punycode_domain="apexbnk-verify.example",
        matched_bank_id=bank.id,
    )
    db.add(cand)
    db.flush()

    now = datetime.now(timezone.utc)
    ev1 = Evidence(
        candidate_id=cand.id,
        signal_family="lexical",
        evidence_type="lexical_similarity",
        value={"similarity_score": 88.0, "homoglyph_detected": False, "punycode_detected": False, "suspicious_tokens": ["verify"]},
        source="rapidfuzz",
        availability_status="available",
        observed_at=now,
    )
    ev2 = Evidence(
        candidate_id=cand.id,
        signal_family="registration",
        evidence_type="rdap_record",
        value={"error": "timeout"},
        source="rdap.org",
        availability_status="timeout",
        observed_at=now,
    )
    db.add_all([ev1, ev2])
    db.flush()

    res = evaluate_risk([ev1, ev2])
    assert res.score == 46  # 35 lexical + 11 token
    assert res.tier == "low"
    assert len(res.factors) == 2
    assert len(res.unavailable_checks) == 1
    assert res.unavailable_checks[0]["status"] == "timeout"


def test_candidate_and_alert_deduplication(db):
    bank = Bank(name="Apex Bank", country_code="US", aliases=[])
    db.add(bank)
    db.flush()
    db.add(OfficialDomain(bank_id=bank.id, domain="apexbank.example"))
    db.commit()

    c1, skipped1 = ingest_candidate_domain(db, "apexbank-login.example", source="ct_log")
    c2, skipped2 = ingest_candidate_domain(db, "APEXBANK-LOGIN.EXAMPLE.", source="perm_engine")
    assert not skipped1 and not skipped2
    assert c1.id == c2.id
    assert len(c2.observations) == 2

    c2.matched_bank_id = bank.id
    ra1 = RiskAssessment(candidate_id=c2.id, score=65, tier="elevated", factors=[], unavailable_checks=[], ruleset_version="v1.0")
    ra2 = RiskAssessment(candidate_id=c2.id, score=82, tier="high", factors=[], unavailable_checks=[], ruleset_version="v1.0")
    db.add_all([ra1, ra2])
    db.commit()

    a1 = evaluate_and_create_alert(db, c2, ra1)
    a2 = evaluate_and_create_alert(db, c2, ra2)
    assert a1 is not None and a2 is not None
    assert a1.id == a2.id
    assert a2.severity == "high"
    assert db.query(Alert).count() == 1
