"""Pydantic v2 API request and response schemas for BANKSHIELD."""
from datetime import datetime
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, Field


# --- Bank Registry ---
class OfficialDomainCreate(BaseModel):
    domain: str = Field(..., min_length=3, max_length=255)
    verification_source: str = Field(default="manual_registry", max_length=128)
    is_allowlisted: bool = True


class OfficialDomainOut(BaseModel):
    id: UUID
    bank_id: UUID
    domain: str
    verification_source: str
    verified_at: datetime
    is_allowlisted: bool

    model_config = {"from_attributes": True}


class BankCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=200)
    country_code: str = Field(..., min_length=2, max_length=2)
    aliases: list[str] = Field(default_factory=list)
    reference_assets: dict[str, Any] = Field(default_factory=dict)
    official_domains: list[str] = Field(default_factory=list)
    is_demo_data: bool = False


class BankOut(BaseModel):
    id: UUID
    name: str
    country_code: str
    aliases: list[str]
    reference_assets: dict[str, Any]
    status: str
    is_demo_data: bool
    created_at: datetime
    official_domains: list[OfficialDomainOut] = Field(default_factory=list)

    model_config = {"from_attributes": True}


# --- Discovery ---
class DiscoveryJobRequest(BaseModel):
    mode: Literal["ingest", "permutations", "ct_fixture"] = "ingest"
    domains: list[str] = Field(default_factory=list)
    bank_id: UUID | None = None
    source: str = "manual_submission"
    run_enrichment: bool = True
    is_demo_data: bool = False


class DiscoveryJobResponse(BaseModel):
    job_id: str
    status: str
    ingested_count: int
    skipped_allowlisted: int
    candidate_ids: list[UUID] = Field(default_factory=list)


# --- Evidence & Risk ---
class EvidenceOut(BaseModel):
    id: UUID
    candidate_id: UUID
    signal_family: str
    evidence_type: str
    value: dict[str, Any]
    source: str
    availability_status: str
    confidence: float
    observed_at: datetime

    model_config = {"from_attributes": True}


class RiskAssessmentOut(BaseModel):
    id: UUID
    candidate_id: UUID
    score: int
    tier: str
    factors: list[dict[str, Any]]
    unavailable_checks: list[dict[str, Any]]
    ruleset_version: str
    model_version: str | None = None
    assessed_at: datetime

    model_config = {"from_attributes": True}


class CandidateDomainOut(BaseModel):
    id: UUID
    normalized_domain: str
    punycode_domain: str
    matched_bank_id: UUID | None
    matched_bank_name: str | None = None
    lifecycle_status: str
    is_demo_data: bool
    first_seen_at: datetime
    last_seen_at: datetime
    latest_assessment: RiskAssessmentOut | None = None

    model_config = {"from_attributes": True}


class TimelineEventOut(BaseModel):
    timestamp: datetime
    event_type: Literal["observation", "evidence", "risk_assessment", "analyst_action"]
    title: str
    details: dict[str, Any]


class RelationshipNodeOut(BaseModel):
    id: str
    entity_type: str
    label: str


class RelationshipEdgeOut(BaseModel):
    source: str
    target: str
    relation_type: str
    provenance_source: str
    observed_at: datetime


class RelationshipGraphOut(BaseModel):
    candidate_domain: str
    nodes: list[RelationshipNodeOut]
    edges: list[RelationshipEdgeOut]
    disclaimer: str = "Shared infrastructure is an investigative clue, not proof of common ownership or malicious coordination."


# --- Alerts & Analyst Feedback ---
class AlertOut(BaseModel):
    id: UUID
    candidate_id: UUID
    candidate_domain: str | None = None
    bank_id: UUID
    bank_name: str | None = None
    risk_assessment_id: UUID
    score: int | None = None
    severity: str
    status: str
    is_demo_data: bool = False
    created_at: datetime
    acknowledged_at: datetime | None = None
    updated_at: datetime

    model_config = {"from_attributes": True}


class AlertUpdateRequest(BaseModel):
    status: Literal["open", "acknowledged", "under_review", "resolved", "suppressed"]


class DispositionRequest(BaseModel):
    disposition: Literal["under_review", "likely_benign", "confirmed_impersonation", "unresolved"]
    note: str = Field(default="", max_length=2000)


class AnalystActionOut(BaseModel):
    id: UUID
    alert_id: UUID | None
    candidate_id: UUID
    actor_id: str
    action: str
    disposition: str | None
    note: str
    created_at: datetime

    model_config = {"from_attributes": True}
