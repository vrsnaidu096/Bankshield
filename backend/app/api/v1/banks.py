"""FastAPI v1 routes: Banks."""
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.modules.bank_registry import add_official_domain, create_bank, list_banks
from app.schemas import BankCreate, BankOut, OfficialDomainCreate, OfficialDomainOut
from app.security import Actor, require_role

router = APIRouter(prefix="/banks", tags=["Bank Registry"])


@router.post("", response_model=BankOut, status_code=status.HTTP_201_CREATED)
def api_create_bank(
    payload: BankCreate,
    db: Session = Depends(get_db),
    _actor: Actor = Depends(require_role("admin")),
):
    return create_bank(db, payload)


@router.get("", response_model=list[BankOut])
def api_list_banks(
    q: str | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    _actor: Actor = Depends(require_role("viewer")),
):
    return list_banks(db, q=q, limit=limit, offset=offset)


@router.post("/{bank_id}/domains", response_model=OfficialDomainOut, status_code=status.HTTP_201_CREATED)
def api_add_official_domain(
    bank_id: UUID,
    payload: OfficialDomainCreate,
    db: Session = Depends(get_db),
    _actor: Actor = Depends(require_role("admin")),
):
    try:
        return add_official_domain(db, bank_id, payload)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
