"""Safe synthetic demo seeder for BANKSHIELD (explicitly tagged is_demo_data=True)."""
from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Bank, Evidence, OfficialDomain, RiskAssessment
from app.modules.alerting import evaluate_and_create_alert
from app.modules.domain_correlation import sync_candidate_relationships
from app.modules.domain_discovery import ingest_candidate_domain
from app.modules.lexical_detection import analyze_lexical_similarity
from app.modules.risk_engine import evaluate_risk


def _record_assessment(db: Session, cand, assessed_at: datetime) -> RiskAssessment:
    ev_items = list(db.scalars(select(Evidence).where(Evidence.candidate_id == cand.id)).all())
    risk = evaluate_risk(ev_items)
    ra = RiskAssessment(
        candidate_id=cand.id,
        score=risk.score,
        tier=risk.tier,
        factors=risk.factors,
        unavailable_checks=risk.unavailable_checks,
        ruleset_version=risk.ruleset_version,
        assessed_at=assessed_at,
    )
    db.add(ra)
    db.flush()
    return ra


def seed_demo_data(db: Session) -> None:
    """Seed synthetic banks and practical lookalike campaign fixtures if DB is empty."""
    existing = db.scalar(select(Bank).limit(1))
    if existing is not None:
        return

    bank_specs = [
        {
            "name": "Meridian Global Bank (DEMO)",
            "country_code": "GB",
            "aliases": ["Meridian Bank", "MeridianGlobal"],
            "domain": "meridianglobalbank.example",
            "dhash": "a1b2c3d4e5f60718",
        },
        {
            "name": "NordicTrust Commercial Bank (DEMO)",
            "country_code": "SE",
            "aliases": ["NordicTrust", "Nordic Trust"],
            "domain": "nordictrust.example",
            "dhash": "b2c3d4e5f6a70819",
        },
        {
            "name": "Pacific Horizon Bank (DEMO)",
            "country_code": "SG",
            "aliases": ["Pacific Horizon", "PHBank"],
            "domain": "pacifichorizon.example",
            "dhash": "c3d4e5f6a7b80920",
        },
    ]

    banks: list[Bank] = []
    for spec in bank_specs:
        bank = Bank(
            name=spec["name"],
            country_code=spec["country_code"],
            aliases=spec["aliases"],
            reference_assets={"primary_dhash": spec["dhash"]},
            is_demo_data=True,
        )
        db.add(bank)
        db.flush()
        db.add(
            OfficialDomain(
                bank_id=bank.id,
                domain=spec["domain"],
                verification_source="synthetic_demo_registry",
                is_allowlisted=True,
            )
        )
        banks.append(bank)
    db.commit()
    for b in banks:
        db.refresh(b)

    now = datetime.now(timezone.utc)
    fixtures = [
        {
            "domain": "mеridianglobalbank-secure.example",  # Cyrillic 'е' homoglyph
            "source": "demo_ct_fixture",
            "dns_ips": ["198.51.100.42"],
            "ns": ["ns1.demo-host.example", "ns2.demo-host.example"],
            "rdap_age_days": 3,
            "rdap_status": "available",
            "ct_count": 1,
            "cert_serial": "demo-serial-01",
            "visual_sim": 0.91,
            "visual_hash": "a1b2c3d4e5f60719",
            "page_title": "Meridian Global Banking - Sign In (DEMO)",
            "age_hours": 48,
            "progressive": True,
        },
        {
            "domain": "meridianglobalbnk-login.example",
            "source": "demo_permutation_engine",
            "dns_ips": ["198.51.100.42"],  # Shared IP with first candidate
            "ns": ["ns1.demo-host.example"],
            "rdap_age_days": 12,
            "rdap_status": "available",
            "ct_count": 1,
            "cert_serial": "demo-serial-02",
            "visual_sim": None,
            "visual_hash": None,
            "page_title": None,
            "age_hours": 24,
            "progressive": False,
        },
        {
            "domain": "nordictrust-verify.example",
            "source": "demo_ct_fixture",
            "dns_ips": ["203.0.113.77"],
            "ns": ["ns1.nordic-cdn.example"],
            "rdap_age_days": 5,
            "rdap_status": "available",
            "ct_count": 2,
            "cert_serial": "demo-serial-nt-09",  # Shared cert with nordic-trust-auth
            "visual_sim": 0.88,
            "visual_hash": "b2c3d4e5f6a7081a",
            "page_title": "NordicTrust Online Banking Verification (DEMO)",
            "age_hours": 36,
            "progressive": True,
        },
        {
            "domain": "nordic-trust-auth.example",
            "source": "demo_permutation_engine",
            "dns_ips": ["203.0.113.77"],  # Shared IP with nordictrust-verify
            "ns": ["ns1.nordic-cdn.example"],
            "rdap_age_days": None,
            "rdap_status": "timeout",  # Demonstrates unavailable check visibility
            "ct_count": 1,
            "cert_serial": "demo-serial-nt-09",
            "visual_sim": None,
            "visual_hash": None,
            "page_title": None,
            "age_hours": 14,
            "progressive": False,
        },
        {
            "domain": "pacifichorizon-portal.example",
            "source": "demo_ct_fixture",
            "dns_ips": ["192.0.2.88"],
            "ns": ["ns1.ph-cloud.example"],
            "rdap_age_days": 18,
            "rdap_status": "available",
            "ct_count": 1,
            "cert_serial": "demo-serial-ph-04",
            "visual_sim": None,
            "visual_hash": None,
            "page_title": None,
            "age_hours": 8,
            "progressive": False,
        },
        {
            "domain": "meridian-lifestyle-blog.example",
            "source": "demo_ct_fixture",
            "dns_ips": ["203.0.113.15"],
            "ns": ["ns1.blog-cdn.example"],
            "rdap_age_days": 940,
            "rdap_status": "available",
            "ct_count": 2,
            "cert_serial": "demo-serial-blog-01",
            "visual_sim": None,
            "visual_hash": None,
            "page_title": None,
            "age_hours": 60,
            "progressive": False,
        },
    ]

    for fx in fixtures:
        t0 = now - timedelta(hours=fx["age_hours"])
        cand, _ = ingest_candidate_domain(
            db,
            raw_domain=fx["domain"],
            source=fx["source"],
            raw_reference={"demo_fixture": True},
            is_demo_data=True,
        )
        if not cand:
            continue
        cand.first_seen_at = t0

        lex = analyze_lexical_similarity(cand.normalized_domain, banks)
        if lex.matched_bank:
            cand.matched_bank_id = lex.matched_bank.id

        db.add(
            Evidence(
                candidate_id=cand.id,
                signal_family="lexical",
                evidence_type="lexical_similarity",
                value=lex.to_evidence_value(),
                source="rapidfuzz_lexical_engine",
                availability_status="available",
                confidence=0.95,
                observed_at=t0,
            )
        )
        db.add(
            Evidence(
                candidate_id=cand.id,
                signal_family="certificate",
                evidence_type="ct_observation",
                value={
                    "certificate_count": fx["ct_count"],
                    "latest_issuer": "Demo CA",
                    "serial_number": fx["cert_serial"],
                },
                source="demo_ct_fixture",
                availability_status="available",
                confidence=0.8,
                observed_at=t0 + timedelta(minutes=15),
            )
        )
        db.flush()

        if fx["progressive"]:
            _record_assessment(db, cand, t0 + timedelta(hours=1))

        t1 = t0 + timedelta(hours=12)
        db.add(
            Evidence(
                candidate_id=cand.id,
                signal_family="dns",
                evidence_type="dns_records",
                value={"records": {"A": fx["dns_ips"], "NS": fx["ns"], "AAAA": [], "MX": []}},
                source="demo_dns_fixture",
                availability_status="available",
                confidence=0.9,
                observed_at=t1,
            )
        )
        db.add(
            Evidence(
                candidate_id=cand.id,
                signal_family="registration",
                evidence_type="rdap_record",
                value=(
                    {"domain_age_days": fx["rdap_age_days"], "status": ["active"]}
                    if fx["rdap_status"] == "available"
                    else {"error": "RDAP lookup timed out"}
                ),
                source="demo_rdap_fixture",
                availability_status=fx["rdap_status"],
                confidence=0.85 if fx["rdap_status"] == "available" else 0.0,
                observed_at=t1 + timedelta(minutes=5),
            )
        )
        db.flush()

        if fx["progressive"] and fx["visual_sim"] is not None:
            _record_assessment(db, cand, t1 + timedelta(hours=1))
            t2 = now - timedelta(hours=2)
            db.add(
                Evidence(
                    candidate_id=cand.id,
                    signal_family="visual",
                    evidence_type="visual_similarity",
                    value={
                        "visual_similarity": fx["visual_sim"],
                        "perceptual_dhash": fx["visual_hash"],
                        "page_title": fx["page_title"],
                        "isolated_capture": True,
                    },
                    source="demo_visual_fixture",
                    availability_status="available",
                    confidence=0.9,
                    observed_at=t2,
                )
            )
            db.flush()
            ra = _record_assessment(db, cand, t2 + timedelta(minutes=5))
        else:
            ra = _record_assessment(db, cand, t1 + timedelta(minutes=30))

        cand.lifecycle_status = "assessed"
        cand.last_seen_at = ra.assessed_at
        db.commit()
        db.refresh(ra)

        ev_items = list(db.scalars(select(Evidence).where(Evidence.candidate_id == cand.id)).all())
        sync_candidate_relationships(db, cand, ev_items)
        evaluate_and_create_alert(db, cand, ra)
