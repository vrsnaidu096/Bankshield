"""Temporal Intelligence module: chronological history of observations, evidence, scores, and actions."""
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import AnalystAction, Evidence, Observation, RiskAssessment
from app.schemas import TimelineEventOut


def get_candidate_timeline(db: Session, candidate_id: UUID) -> list[TimelineEventOut]:
    events: list[TimelineEventOut] = []

    for obs in db.scalars(select(Observation).where(Observation.candidate_id == candidate_id)).all():
        events.append(
            TimelineEventOut(
                timestamp=obs.observed_at,
                event_type="observation",
                title=f"Observed via {obs.source}",
                details={"raw_domain": obs.raw_domain, "source": obs.source, "reference": obs.raw_reference},
            )
        )

    for ev in db.scalars(select(Evidence).where(Evidence.candidate_id == candidate_id)).all():
        events.append(
            TimelineEventOut(
                timestamp=ev.observed_at,
                event_type="evidence",
                title=f"{ev.signal_family.upper()} evidence ({ev.availability_status}) from {ev.source}",
                details={"evidence_type": ev.evidence_type, "value": ev.value, "status": ev.availability_status},
            )
        )

    for ra in db.scalars(select(RiskAssessment).where(RiskAssessment.candidate_id == candidate_id)).all():
        events.append(
            TimelineEventOut(
                timestamp=ra.assessed_at,
                event_type="risk_assessment",
                title=f"Risk assessed: {ra.score}/100 ({ra.tier.upper()})",
                details={"score": ra.score, "tier": ra.tier, "factors": ra.factors, "ruleset_version": ra.ruleset_version},
            )
        )

    for act in db.scalars(select(AnalystAction).where(AnalystAction.candidate_id == candidate_id)).all():
        events.append(
            TimelineEventOut(
                timestamp=act.created_at,
                event_type="analyst_action",
                title=f"Analyst {act.action}: {act.disposition or ''}".strip(),
                details={"actor_id": act.actor_id, "disposition": act.disposition, "note": act.note},
            )
        )

    events.sort(key=lambda e: e.timestamp)
    return events
