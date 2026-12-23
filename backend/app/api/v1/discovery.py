"""FastAPI v1 routes: Discovery Jobs."""
import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.events import broadcaster
from app.models import Bank
from app.modules.domain_discovery import generate_domain_permutations, ingest_candidate_domain
from app.schemas import DiscoveryJobRequest, DiscoveryJobResponse
from app.security import Actor, require_role
from app.workers.tasks import process_candidate_pipeline, run_candidate_pipeline_sync

router = APIRouter(prefix="/discovery", tags=["Discovery"])


@router.post("/jobs", response_model=DiscoveryJobResponse, status_code=status.HTTP_202_ACCEPTED)
def api_trigger_discovery_job(
    payload: DiscoveryJobRequest,
    db: Session = Depends(get_db),
    _actor: Actor = Depends(require_role("analyst")),
):
    job_id = str(uuid.uuid4())
    domains_to_ingest = list(payload.domains)

    if payload.mode == "permutations":
        if not payload.bank_id:
            raise HTTPException(status_code=400, detail="bank_id is required for permutations mode")
        bank = db.get(Bank, payload.bank_id)
        if not bank or not bank.official_domains:
            raise HTTPException(status_code=404, detail="Bank or official domains not found")
        for od in bank.official_domains:
            domains_to_ingest.extend(generate_domain_permutations(od.domain, limit=10))

    candidate_ids: list[uuid.UUID] = []
    skipped = 0
    for raw_dom in domains_to_ingest:
        cand, was_skipped = ingest_candidate_domain(
            db,
            raw_domain=raw_dom,
            source=payload.source,
            raw_reference={"job_id": job_id, "mode": payload.mode},
            is_demo_data=payload.is_demo_data,
        )
        if was_skipped:
            skipped += 1
            continue
        if cand:
            candidate_ids.append(cand.id)
            if settings.celery_task_always_eager:
                run_candidate_pipeline_sync(cand.id, run_external_enrichment=payload.run_enrichment)
            else:
                process_candidate_pipeline.delay(str(cand.id), run_external_enrichment=payload.run_enrichment)

    broadcaster.publish(
        "discovery_job_completed",
        {"job_id": job_id, "mode": payload.mode, "ingested": len(candidate_ids), "skipped": skipped},
    )
    return DiscoveryJobResponse(
        job_id=job_id,
        status="queued" if not settings.celery_task_always_eager else "completed",
        ingested_count=len(candidate_ids),
        skipped_allowlisted=skipped,
        candidate_ids=candidate_ids,
    )
