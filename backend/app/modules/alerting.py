"""Alerting module: threshold evaluation, active-alert deduplication, and notification dispatch."""
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.events import broadcaster
from app.models import Alert, CandidateDomain, RiskAssessment

ACTIVE_ALERT_STATUSES = ("open", "acknowledged", "under_review")


def evaluate_and_create_alert(
    db: Session,
    candidate: CandidateDomain,
    assessment: RiskAssessment,
) -> Alert | None:
    """Create or update a deduplicated active alert when score crosses threshold."""
    if candidate.matched_bank_id is None or assessment.score < settings.alert_score_threshold:
        return None

    severity = assessment.tier if assessment.tier in ("elevated", "high", "critical") else "elevated"

    existing = db.scalar(
        select(Alert).where(
            Alert.candidate_id == candidate.id,
            Alert.bank_id == candidate.matched_bank_id,
            Alert.status.in_(ACTIVE_ALERT_STATUSES),
        )
    )
    if existing:
        existing.risk_assessment_id = assessment.id
        existing.severity = severity
        db.commit()
        db.refresh(existing)
        return existing

    alert = Alert(
        candidate_id=candidate.id,
        bank_id=candidate.matched_bank_id,
        risk_assessment_id=assessment.id,
        severity=severity,
        status="open",
    )
    db.add(alert)
    db.commit()
    db.refresh(alert)

    broadcaster.publish(
        "alert_created",
        {
            "alert_id": str(alert.id),
            "candidate_domain": candidate.normalized_domain,
            "severity": alert.severity,
            "score": assessment.score,
        },
    )
    return alert


def list_alerts(
    db: Session,
    status: str | None = None,
    severity: str | None = None,
    bank_id: UUID | None = None,
    limit: int = 50,
    offset: int = 0,
) -> list[Alert]:
    stmt = select(Alert).order_by(Alert.created_at.desc())
    if status:
        stmt = stmt.where(Alert.status == status)
    if severity:
        stmt = stmt.where(Alert.severity == severity)
    if bank_id:
        stmt = stmt.where(Alert.bank_id == bank_id)
    return list(db.scalars(stmt.limit(limit).offset(offset)).all())
