"""Domain discovery module: ingestion, deduplication, and permutation generation."""
from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Bank, CandidateDomain, Observation
from app.modules.bank_registry import is_allowlisted_official_domain
from app.modules.domain_normalization import normalize_domain


def generate_domain_permutations(official_domain: str, limit: int = 20) -> list[str]:
    """Generate synthetic lookalike permutations (substitution, omission, hyphenation, tokens)."""
    norm = normalize_domain(official_domain)
    parts = norm.registrable_domain.split(".", 1)
    label = parts[0]
    tld = parts[1] if len(parts) > 1 else "com"
    perms: list[str] = []

    # Omission
    if len(label) > 4:
        perms.append(f"{label[:-1]}.{tld}")
        perms.append(f"{label[0]}{label[2:]}.{tld}")
    # Hyphen & suspicious token insertion
    for tok in ("secure", "login", "verify", "online", "auth"):
        perms.append(f"{label}-{tok}.{tld}")
    # Common digit/char substitution
    for src, dst in (("o", "0"), ("l", "1"), ("e", "3"), ("a", "4")):
        if src in label:
            perms.append(f"{label.replace(src, dst, 1)}.{tld}")
    # Transposition
    if len(label) > 3:
        perms.append(f"{label[0]}{label[2]}{label[1]}{label[3:]}.{tld}")

    deduped = list(dict.fromkeys(perms))
    return deduped[:limit]


def ingest_candidate_domain(
    db: Session,
    raw_domain: str,
    source: str,
    raw_reference: dict | None = None,
    is_demo_data: bool = False,
) -> tuple[CandidateDomain | None, bool]:
    """Normalize, check allowlist, deduplicate CandidateDomain, and record immutable Observation.

    Returns (candidate, skipped_due_to_allowlist).
    """
    norm = normalize_domain(raw_domain)
    if is_allowlisted_official_domain(db, norm.normalized):
        return None, True

    now = datetime.now(timezone.utc)
    candidate = db.scalar(select(CandidateDomain).where(CandidateDomain.normalized_domain == norm.normalized))
    if candidate is None:
        candidate = CandidateDomain(
            normalized_domain=norm.normalized,
            punycode_domain=norm.punycode,
            lifecycle_status="discovered",
            is_demo_data=is_demo_data,
            first_seen_at=now,
            last_seen_at=now,
        )
        db.add(candidate)
        db.flush()
    else:
        candidate.last_seen_at = now

    observation = Observation(
        candidate_id=candidate.id,
        source=source,
        raw_domain=raw_domain,
        raw_reference=raw_reference or {},
        observed_at=now,
        status="recorded",
    )
    db.add(observation)
    db.commit()
    db.refresh(candidate)
    return candidate, False


def list_candidates(
    db: Session,
    bank_id: UUID | None = None,
    status: str | None = None,
    q: str | None = None,
    limit: int = 50,
    offset: int = 0,
) -> list[CandidateDomain]:
    stmt = select(CandidateDomain).order_by(CandidateDomain.last_seen_at.desc())
    if bank_id:
        stmt = stmt.where(CandidateDomain.matched_bank_id == bank_id)
    if status:
        stmt = stmt.where(CandidateDomain.lifecycle_status == status)
    if q:
        stmt = stmt.where(CandidateDomain.normalized_domain.ilike(f"%{q}%"))
    return list(db.scalars(stmt.limit(limit).offset(offset)).all())
