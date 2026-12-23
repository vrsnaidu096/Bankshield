"""Bank Registry module: verified institutions, official domains, aliases, and allowlists."""
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models import Bank, OfficialDomain
from app.modules.domain_normalization import normalize_domain
from app.schemas import BankCreate, OfficialDomainCreate


def create_bank(db: Session, payload: BankCreate) -> Bank:
    bank = Bank(
        name=payload.name.strip(),
        country_code=payload.country_code.upper(),
        aliases=[a.strip() for a in payload.aliases if a.strip()],
        reference_assets=payload.reference_assets,
        is_demo_data=payload.is_demo_data,
    )
    db.add(bank)
    db.flush()

    for raw_dom in payload.official_domains:
        norm = normalize_domain(raw_dom)
        existing = db.scalar(select(OfficialDomain).where(OfficialDomain.domain == norm.normalized))
        if not existing:
            db.add(
                OfficialDomain(
                    bank_id=bank.id,
                    domain=norm.normalized,
                    verification_source="initial_registration",
                    is_allowlisted=True,
                )
            )
    db.commit()
    db.refresh(bank)
    return bank


def list_banks(db: Session, q: str | None = None, limit: int = 50, offset: int = 0) -> list[Bank]:
    stmt = select(Bank).options(selectinload(Bank.official_domains)).order_by(Bank.created_at.desc())
    if q:
        stmt = stmt.where(Bank.name.ilike(f"%{q}%"))
    return list(db.scalars(stmt.limit(limit).offset(offset)).all())


def add_official_domain(db: Session, bank_id: UUID, payload: OfficialDomainCreate) -> OfficialDomain:
    bank = db.get(Bank, bank_id)
    if not bank:
        raise ValueError("Bank not found")
    norm = normalize_domain(payload.domain)
    existing = db.scalar(select(OfficialDomain).where(OfficialDomain.domain == norm.normalized))
    if existing:
        return existing
    dom = OfficialDomain(
        bank_id=bank_id,
        domain=norm.normalized,
        verification_source=payload.verification_source,
        is_allowlisted=payload.is_allowlisted,
    )
    db.add(dom)
    db.commit()
    db.refresh(dom)
    return dom


def is_allowlisted_official_domain(db: Session, normalized_domain: str) -> bool:
    dom = db.scalar(
        select(OfficialDomain).where(
            OfficialDomain.domain == normalized_domain,
            OfficialDomain.is_allowlisted.is_(True),
        )
    )
    return dom is not None
