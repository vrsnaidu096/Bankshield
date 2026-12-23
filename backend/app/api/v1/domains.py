"""FastAPI v1 routes: Candidate Domains, Evidence, Timeline, Relationships."""
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Bank, CandidateDomain, Evidence, RiskAssessment
from app.modules.domain_correlation import build_relationship_graph
from app.modules.domain_discovery import list_candidates
from app.modules.temporal_intelligence import get_candidate_timeline
from app.schemas import (
    CandidateDomainOut,
    EvidenceOut,
    RelationshipGraphOut,
    RiskAssessmentOut,
    TimelineEventOut,
)
from app.security import Actor, require_role

router = APIRouter(prefix="/domains", tags=["Domain Investigation"])


def _enrich_candidate_out(db: Session, cand: CandidateDomain) -> CandidateDomainOut:
    latest = db.scalar(
        select(RiskAssessment)
        .where(RiskAssessment.candidate_id == cand.id)
        .order_by(RiskAssessment.assessed_at.desc())
        .limit(1)
    )
    bank = db.get(Bank, cand.matched_bank_id) if cand.matched_bank_id else None
    return CandidateDomainOut(
        id=cand.id,
        normalized_domain=cand.normalized_domain,
        punycode_domain=cand.punycode_domain,
        matched_bank_id=cand.matched_bank_id,
        matched_bank_name=bank.name if bank else None,
        lifecycle_status=cand.lifecycle_status,
        is_demo_data=cand.is_demo_data,
        first_seen_at=cand.first_seen_at,
        last_seen_at=cand.last_seen_at,
        latest_assessment=RiskAssessmentOut.model_validate(latest) if latest else None,
    )


@router.get("", response_model=list[CandidateDomainOut])
def api_list_domains(
    bank_id: UUID | None = Query(default=None),
    status: str | None = Query(default=None),
    q: str | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    _actor: Actor = Depends(require_role("viewer")),
):
    cands = list_candidates(db, bank_id=bank_id, status=status, q=q, limit=limit, offset=offset)
    return [_enrich_candidate_out(db, c) for c in cands]


@router.get("/{domain_id}", response_model=CandidateDomainOut)
def api_get_domain(
    domain_id: UUID,
    db: Session = Depends(get_db),
    _actor: Actor = Depends(require_role("viewer")),
):
    cand = db.get(CandidateDomain, domain_id)
    if not cand:
        raise HTTPException(status_code=404, detail="Candidate domain not found")
    return _enrich_candidate_out(db, cand)


@router.get("/{domain_id}/evidence", response_model=list[EvidenceOut])
def api_get_domain_evidence(
    domain_id: UUID,
    db: Session = Depends(get_db),
    _actor: Actor = Depends(require_role("viewer")),
):
    if not db.get(CandidateDomain, domain_id):
        raise HTTPException(status_code=404, detail="Candidate domain not found")
    return list(
        db.scalars(
            select(Evidence).where(Evidence.candidate_id == domain_id).order_by(Evidence.observed_at.desc())
        ).all()
    )


@router.get("/{domain_id}/timeline", response_model=list[TimelineEventOut])
def api_get_domain_timeline(
    domain_id: UUID,
    db: Session = Depends(get_db),
    _actor: Actor = Depends(require_role("viewer")),
):
    if not db.get(CandidateDomain, domain_id):
        raise HTTPException(status_code=404, detail="Candidate domain not found")
    return get_candidate_timeline(db, domain_id)


@router.get("/{domain_id}/relationships", response_model=RelationshipGraphOut)
def api_get_domain_relationships(
    domain_id: UUID,
    db: Session = Depends(get_db),
    _actor: Actor = Depends(require_role("viewer")),
):
    try:
        return build_relationship_graph(db, domain_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
