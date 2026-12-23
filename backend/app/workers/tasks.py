"""Celery background tasks & synchronous pipeline orchestrator."""
from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.database import SessionLocal
from app.events import broadcaster
from app.models import Bank, CandidateDomain, Evidence, RiskAssessment
from app.modules.alerting import evaluate_and_create_alert
from app.modules.domain_correlation import sync_candidate_relationships
from app.modules.intelligence_enrichment import enrich_ct_logs, enrich_dns, enrich_rdap
from app.modules.lexical_detection import analyze_lexical_similarity
from app.modules.risk_engine import evaluate_risk
from app.workers.celery_app import celery_app


def run_candidate_pipeline_sync(candidate_id: UUID, run_external_enrichment: bool = True) -> dict:
    """Execute lexical analysis, async enrichment, risk scoring, correlation, and alerting."""
    db = SessionLocal()
    try:
        candidate = db.get(CandidateDomain, candidate_id)
        if not candidate:
            return {"status": "not_found", "candidate_id": str(candidate_id)}

        banks = list(db.scalars(select(Bank).options(selectinload(Bank.official_domains))).all())
        lex = analyze_lexical_similarity(candidate.normalized_domain, banks)
        if lex.matched_bank is not None:
            candidate.matched_bank_id = lex.matched_bank.id

        now = datetime.now(timezone.utc)
        db.add(
            Evidence(
                candidate_id=candidate.id,
                signal_family="lexical",
                evidence_type="lexical_similarity",
                value=lex.to_evidence_value(),
                source="rapidfuzz_lexical_engine",
                availability_status="available",
                confidence=0.95,
                observed_at=now,
            )
        )

        if run_external_enrichment:
            for res in (
                enrich_dns(candidate.punycode_domain),
                enrich_rdap(candidate.punycode_domain),
                enrich_ct_logs(candidate.punycode_domain),
            ):
                db.add(
                    Evidence(
                        candidate_id=candidate.id,
                        signal_family=res.signal_family,
                        evidence_type=res.evidence_type,
                        value=res.value,
                        source=res.source,
                        availability_status=res.availability_status,
                        confidence=res.confidence,
                        observed_at=datetime.now(timezone.utc),
                    )
                )

        db.flush()
        all_evidence = list(db.scalars(select(Evidence).where(Evidence.candidate_id == candidate.id)).all())

        risk = evaluate_risk(all_evidence)
        assessment = RiskAssessment(
            candidate_id=candidate.id,
            score=risk.score,
            tier=risk.tier,
            factors=risk.factors,
            unavailable_checks=risk.unavailable_checks,
            ruleset_version=risk.ruleset_version,
            assessed_at=datetime.now(timezone.utc),
        )
        db.add(assessment)
        candidate.lifecycle_status = "assessed"
        db.commit()
        db.refresh(assessment)

        sync_candidate_relationships(db, candidate, all_evidence)
        alert = evaluate_and_create_alert(db, candidate, assessment)

        broadcaster.publish(
            "candidate_assessed",
            {
                "candidate_id": str(candidate.id),
                "normalized_domain": candidate.normalized_domain,
                "score": assessment.score,
                "tier": assessment.tier,
                "alert_id": str(alert.id) if alert else None,
            },
        )
        return {
            "status": "assessed",
            "candidate_id": str(candidate.id),
            "score": assessment.score,
            "tier": assessment.tier,
        }
    finally:
        db.close()


@celery_app.task(name="app.workers.tasks.process_candidate_pipeline", bind=True, max_retries=3)
def process_candidate_pipeline(self, candidate_id: str, run_external_enrichment: bool = True) -> dict:
    try:
        return run_candidate_pipeline_sync(UUID(candidate_id), run_external_enrichment=run_external_enrichment)
    except Exception as exc:
        raise self.retry(exc=exc, countdown=5)
