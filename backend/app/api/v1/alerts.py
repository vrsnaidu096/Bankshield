"""FastAPI v1 routes: Alerts & Analyst Dispositions."""
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Alert, Bank, CandidateDomain, RiskAssessment
from app.modules.alerting import list_alerts
from app.modules.analyst_feedback import record_disposition, update_alert_status
from app.schemas import AlertOut, AlertUpdateRequest, AnalystActionOut, DispositionRequest
from app.security import Actor, require_role

router = APIRouter(prefix="/alerts", tags=["Alerts & Dispositions"])


def _enrich_alert(db: Session, alert: Alert) -> AlertOut:
    cand = db.get(CandidateDomain, alert.candidate_id)
    bank = db.get(Bank, alert.bank_id)
    ra = db.get(RiskAssessment, alert.risk_assessment_id)
    return AlertOut(
        id=alert.id,
        candidate_id=alert.candidate_id,
        candidate_domain=cand.normalized_domain if cand else None,
        bank_id=alert.bank_id,
        bank_name=bank.name if bank else None,
        risk_assessment_id=alert.risk_assessment_id,
        score=ra.score if ra else None,
        severity=alert.severity,
        status=alert.status,
        is_demo_data=cand.is_demo_data if cand else False,
        created_at=alert.created_at,
        acknowledged_at=alert.acknowledged_at,
        updated_at=alert.updated_at,
    )


@router.get("", response_model=list[AlertOut])
def api_list_alerts(
    status: str | None = Query(default=None),
    severity: str | None = Query(default=None),
    bank_id: UUID | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    _actor: Actor = Depends(require_role("viewer")),
):
    return [_enrich_alert(db, a) for a in list_alerts(db, status=status, severity=severity, bank_id=bank_id, limit=limit, offset=offset)]


@router.patch("/{alert_id}", response_model=AlertOut)
def api_update_alert(
    alert_id: UUID,
    payload: AlertUpdateRequest,
    db: Session = Depends(get_db),
    actor: Actor = Depends(require_role("analyst")),
):
    try:
        updated = update_alert_status(db, alert_id, payload, actor_id=actor.actor_id)
        return _enrich_alert(db, updated)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/{alert_id}/disposition", response_model=AnalystActionOut)
def api_record_disposition(
    alert_id: UUID,
    payload: DispositionRequest,
    db: Session = Depends(get_db),
    actor: Actor = Depends(require_role("analyst")),
):
    try:
        return record_disposition(db, alert_id, payload, actor_id=actor.actor_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
