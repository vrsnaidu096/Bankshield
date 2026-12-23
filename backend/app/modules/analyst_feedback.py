"""Analyst feedback module: disposition updates and immutable audit trail."""
from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy.orm import Session

from app.models import Alert, AnalystAction, CandidateDomain
from app.schemas import AlertUpdateRequest, DispositionRequest


def update_alert_status(
    db: Session,
    alert_id: UUID,
    payload: AlertUpdateRequest,
    actor_id: str,
) -> Alert:
    alert = db.get(Alert, alert_id)
    if not alert:
        raise ValueError("Alert not found")

    alert.status = payload.status
    if payload.status == "acknowledged" and alert.acknowledged_at is None:
        alert.acknowledged_at = datetime.now(timezone.utc)

    db.add(
        AnalystAction(
            alert_id=alert.id,
            candidate_id=alert.candidate_id,
            actor_id=actor_id,
            action="alert_status_updated",
            disposition=None,
            note=f"Status changed to {payload.status}",
        )
    )
    db.commit()
    db.refresh(alert)
    return alert


def record_disposition(
    db: Session,
    alert_id: UUID,
    payload: DispositionRequest,
    actor_id: str,
) -> AnalystAction:
    alert = db.get(Alert, alert_id)
    if not alert:
        raise ValueError("Alert not found")

    candidate = db.get(CandidateDomain, alert.candidate_id)
    if candidate:
        candidate.lifecycle_status = payload.disposition

    if payload.disposition in ("likely_benign", "confirmed_impersonation"):
        alert.status = "resolved"
    elif payload.disposition == "under_review":
        alert.status = "under_review"

    action = AnalystAction(
        alert_id=alert.id,
        candidate_id=alert.candidate_id,
        actor_id=actor_id,
        action="disposition_recorded",
        disposition=payload.disposition,
        note=payload.note,
    )
    db.add(action)
    db.commit()
    db.refresh(action)
    return action
