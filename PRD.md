# BANKSHIELD — Product Requirements Document (PRD)

**Tagline:** Detect Early. Defend Before Damage.  
**Scope:** Global Bank-Domain Impersonation Detection & Threat Intelligence Platform  
**Backend Baseline:** Locked for Hackathon MVP (Python + FastAPI Modular Monolith, Celery + Redis, PostgreSQL)

---

## 1. Document Control and Version History

| Field | Value |
| :--- | :--- |
| **Product** | BANKSHIELD |
| **Document Type** | Product Requirements Document (PRD) |
| **Version** | 1.0 (Implementation-Ready Master Specification) |
| **Date** | 23 December 2026 |
| **Status** | Locked Backend Baseline for Hackathon MVP |
| **Scope** | Any legitimate banking institution and official domain worldwide |
| **Audience** | Product, Frontend, Backend, AI/ML, Security, and Hackathon Engineering Teams |

### Implementation & Capability Status Legend
To maintain strict engineering honesty, every capability in this document is categorized as:
- **Implemented:** None at v1.0 (greenfield specification).
- **Planned (MVP P0 / P1):** Core capabilities targeted for the hackathon MVP build.
- **Optional Extension (P2):** Post-MVP enhancements (e.g., supervised ML classifier) not required for MVP delivery.
- **Assumptions Requiring Validation:** Unverified external constraints (e.g., CT log ingestion latency, RDAP rate limits per TLD, labelled dataset availability).

### Version History
| Version | Date | Author | Summary of Changes |
| :--- | :--- | :--- | :--- |
| 0.9 | 2026-12-23 | Architecture & Product | Initial locked backend baseline and functional scope |
| 1.0 | 2026-12-23 | Principal PM & Security Architecture | Complete 31-section implementation-ready PRD |

---

## 2. Executive Summary

**BANKSHIELD** is a proactive cyber-threat intelligence platform that discovers, investigates, prioritizes, and alerts on internet domains that may impersonate legitimate banking institutions worldwide. It combines continuous domain discovery, canonical normalization, lexical similarity analysis, asynchronous registration (RDAP) and DNS intelligence, Certificate Transparency (CT) observations, isolated visual website comparison, threat-feed context, infrastructure relationship graphing, and temporal evidence tracking.

**Core Proposition:**
> *"We don't just detect phishing domains. We discover emerging bank impersonation threats, correlate their digital footprints, and warn financial institutions before those threats mature into attacks."*

**Critical Design Principle:** BANKSHIELD is an **early-warning, prioritization, and analyst-investigation system**—not an automated definitive malware verdict. It explains *why* a domain was flagged, preserves immutable evidence history with source provenance and timestamps, surfaces unavailable checks transparently, and requires human review before a candidate is confirmed as an impersonation.

---

## 3. Product Vision

**Vision:** *Detect Early. Defend Before Damage.*

Build a globally applicable, evidence-driven early-warning platform that narrows the window between the first observable digital footprint of a lookalike banking domain (e.g., certificate issuance, registration, or DNS provisioning) and its identification by the targeted financial institution's security team.

---

## 4. Product Objectives

1. **Global Registry Coverage:** Monitor verified bank identities, brand aliases, official domains, and trusted reference assets worldwide without geographic restriction.
2. **Proactive Discovery:** Ingest newly observed domains from Certificate Transparency logs, permutation engines, and external feeds before phishing campaigns are reported by victims.
3. **Multi-Signal Correlation:** Combine independent lexical, registration, DNS, certificate, visual, and threat-intelligence signals into a unified investigation record.
4. **Explainable Prioritization:** Produce transparent 0–100 risk-prioritization scores backed by contributing factors, source attribution, timestamps, and ruleset versions.
5. **Temporal Tracking:** Preserve immutable observation history (`first_seen_at`, `last_seen_at`, evidence additions, and score deltas) to show how a threat evolves over time.
6. **Actionable Workflows:** Deliver deduplicated alerts and an efficient investigation workspace with human-in-the-loop dispositions.

### Explicit Non-Goals (MVP)
- Guaranteeing maliciousness or predicting attacks with certainty.
- Automatically blocking, taking down, or modifying third-party domains.
- Attributing a domain to a specific threat actor or equating hosting location with attacker location.
- Exhaustively crawling the entire internet or guaranteeing 100% global domain coverage.
- Submitting credentials, interacting with login/payment forms, executing downloads, or running suspicious binaries.
- Replacing an institution's SOC, SIEM, fraud platform, or incident-response workflow.

---

## 5. Problem Statement

Financial institutions worldwide face persistent impersonation threats including typosquatting, Unicode/IDNA homoglyph spoofing, lookalike domains, cloned login/OTP-harvesting pages, and fraudulent payment portals.

Traditional detection workflows often rely on:
- Reactive customer complaints or fraud reports.
- Known malicious-domain blocklists (lagging behind newly provisioned infrastructure).
- Isolated single-signal checks (e.g., standalone registration age or simple string matching) that suffer from high false-positive rates or lack investigative context.

**How Might We:**
*How might we identify potential bank-domain impersonation threats as soon as observable evidence emerges, distinguish suspicious activity from legitimate lookalikes, and deliver explainable early warnings to the right stakeholders?*

---

## 6. Market and Threat Context

- **Attack Lifecycle Gap:** Adversaries frequently register domains, provision DNS, and obtain TLS certificates (logged publicly via Certificate Transparency) hours or days before launching phishing lures.
- **Global Banking Footprint:** Banks operate across multiple countries, languages, scripts (creating IDN/homoglyph exposure), subsidiaries, and official subdomains.
- **Signal Ambiguity:** A newly registered domain, a shared cloud IP, a Let's Encrypt certificate, or lexical similarity to a bank name is **not proof of malicious intent** on its own. Legitimate fintechs, marketing agencies, and unrelated businesses frequently trigger single-signal alerts. Multi-signal correlation and analyst review are essential.

---

## 7. Target Users and Personas

| Persona | Role & Responsibilities | Primary Needs | BANKSHIELD Outcome |
| :--- | :--- | :--- | :--- |
| **Bank SOC / Cybersecurity Analyst** | Investigates emerging phishing & brand threats | Prioritized queue, raw evidence, timeline, disposition | Faster triage with explainable risk factors & audit trail |
| **Threat Intelligence Analyst** | Tracks campaigns and shared infrastructure | Indicator correlation, provenance, graph exploration | Relationship graph linking domains, IPs, NS, and certs |
| **Fraud Prevention Specialist** | Protects customers from credential/OTP theft | Early warning on customer-facing lookalikes | Actionable alerts and exportable case summaries |
| **Bank IT / Domain Administrator** | Manages official digital identity | Verified domain inventory, change visibility | Authoritative bank registry & allowlist management |
| **Security Manager / CISO** | Oversees institutional threat posture | High-level metrics, trends, SLA visibility | Executive overview, tier distribution, and alert posture |
| **Security Authorities / CERTs** | Coordinates cross-institution response | Verifiable, timestamped evidence packages | Exportable investigation reports with source caveats |
| **Bank Customers** *(Indirect)* | End users of digital banking | Reduced exposure to fake banking sites | Earlier detection and mitigation before lures spread |

---

## 8. User Stories

- **US-01 (IT Admin):** As a Bank IT Admin, I want to register our bank's verified official domains, brand aliases, and reference screenshots so that BANKSHIELD monitors the right identity and ignores our legitimate assets.
- **US-02 (SOC Analyst):** As a SOC Analyst, I want newly observed lookalike domains to be automatically normalized and scored with clear factor breakdowns so I can focus on high-priority threats first.
- **US-03 (SOC Analyst):** As a SOC Analyst, I want to see which enrichment checks succeeded, failed, or timed out so I never mistake missing data for a clean domain.
- **US-04 (Threat Intel Analyst):** As a Threat Intel Analyst, I want to view a relationship graph of shared IPs, nameservers, and certificate fingerprints so I can spot potential campaign clusters.
- **US-05 (SOC Analyst):** As a SOC Analyst, I want to view a domain's temporal timeline to see when DNS or visual content changed and how its risk score evolved.
- **US-06 (Fraud Team):** As a Fraud Analyst, I want deduplicated alerts when a domain crosses a configured risk threshold and the ability to record a disposition (`Under Review`, `Likely Benign`, `Confirmed Impersonation`, `Unresolved`) with notes.

---

## 9. Functional Requirements

| ID | Requirement | Priority |
| :--- | :--- | :--- |
| **FR-01** | Authorized users can create/manage bank profiles with verified official domains, aliases, country codes, and trusted reference assets. | **P0** |
| **FR-02** | System ingests candidate domains from modular discovery adapters (CT logs, feeds) and a configurable domain-permutation engine. | **P0** |
| **FR-03** | Candidate domains are normalized consistently (lowercase, trailing-dot strip, IDNA/Punycode conversion, public-suffix parsing) while preserving raw observed strings. | **P0** |
| **FR-04** | Repeated observations are deduplicated into a single `CandidateDomain` record while preserving every immutable `Observation` with source and timestamp. | **P0** |
| **FR-05** | System computes explainable lexical similarity features (edit distance, substitution, insertion, deletion, transposition, hyphenation, homoglyph, brand keywords) against registered bank domains. | **P0** |
| **FR-06** | RDAP, DNS, and certificate enrichment run asynchronously via Celery adapters and persist source-attributed, timestamped `Evidence` (including unavailable/failed check states). | **P0** |
| **FR-07** | Risk Engine calculates a configurable 0–100 prioritization score and tier from available evidence using explainable rules. | **P0** |
| **FR-08** | Every `RiskAssessment` stores contributing factors, evidence references, timestamp, and `ruleset_version`. | **P0** |
| **FR-09** | Analysts can search, filter, and inspect candidate domain details, matched bank, evidence, history, and lifecycle status. | **P0** |
| **FR-10** | System preserves `first_seen_at`, `last_seen_at`, observation history, and historical risk score changes without overwriting prior records. | **P0** |
| **FR-11** | Configured risk thresholds generate `Alert` records; duplicate active alerts for the same candidate/bank are suppressed. | **P0** |
| **FR-12** | Analysts can record dispositions (`under_review`, `likely_benign`, `confirmed_impersonation`, `unresolved`) and investigation notes with full audit logging. | **P0** |
| **FR-13** | Isolated browser worker safely captures public candidate pages and compares visual/structural similarity (perceptual hash, OpenCV) against trusted bank reference assets. | **P1** |
| **FR-14** | System builds and exposes an indicator relationship graph (NetworkX) linking domains via shared IPs, nameservers, certs, and visual assets. | **P1** |
| **FR-15** | External threat-intelligence feeds can be integrated through source-attributed provider adapters. | **P1** |
| **FR-16** | Optional trained ML classifier (Scikit-learn / XGBoost) can augment scoring once validated labelled datasets are available. | **P2** |
| **FR-17** | Email, SMS, and webhook notifications are dispatched via pluggable notification adapters with delivery tracking. | **P1** |
| **FR-18** | Analysts can export an investigation summary (JSON/PDF/Markdown) containing evidence timestamps, provenance, and analytical caveats. | **P1** |

---

## 10. Non-Functional Requirements

| Area | Requirement |
| :--- | :--- |
| **Reliability** | Celery tasks must be idempotent and retryable with exponential backoff; external provider failures must never erase prior PostgreSQL evidence. |
| **Performance** | API reads (`GET /domains`, `GET /alerts`) must remain non-blocking while enrichment runs asynchronously; measure and log p95 API and scoring latencies during MVP testing. |
| **Scalability** | Celery workers scale independently by queue (`discovery`, `enrichment`, `visual`, `scoring`, `alerts`); discovery ingestion is incremental. |
| **Observability** | Structured JSON logs with correlation IDs; inspectable job status, queue depth, provider latency, failure rates, and scoring latency. |
| **Maintainability** | Strict modular monolith boundaries with explicit Python interfaces/protocols; unit tests required for normalization, scoring, and deduplication. |
| **Explainability** | Every score retains factor weights, evidence IDs, timestamps, missing checks, and ruleset/model version. |
| **Portability** | Full local development and demo stack packaged via `docker-compose.yml`. |

---

## 11. System Architecture

### Locked Technology Stack
| Layer | Locked Technology | Responsibility |
| :--- | :--- | :--- |
| **API Backend** | Python + FastAPI | REST API, Pydantic validation, RBAC auth boundary, SSE/WS streaming |
| **Application Structure** | Modular Monolith | Domain modules with explicit interfaces and no circular dependencies |
| **Background Jobs** | Celery | Asynchronous discovery, enrichment, visual analysis, scoring, alerting |
| **Broker / Cache** | Redis | Celery task broker and short-lived cache (NOT system of record) |
| **Primary Database** | PostgreSQL | Durable system of record for all entities, evidence, scores, and audit logs |
| **Domain Discovery** | CT Adapters + Permutation Engine | Observe newly logged certificates and generate candidate permutations |
| **Registration Intel** | RDAP Adapter | Retrieve domain registration metadata where available |
| **Network Intel** | DNS Resolver / Adapter | Resolve A/AAAA/NS/MX/TXT records and track infrastructure changes |
| **Lexical Detection** | RapidFuzz + Custom Python | Typosquatting, homoglyph, and brand-similarity feature extraction |
| **Visual Analysis** | Playwright + OpenCV / pHash | Safe public-page capture and visual comparison in isolated worker |
| **ML Extension** | Scikit-learn / XGBoost | Optional calibrated classifier when labelled data is available (P2) |
| **Relationship Analysis** | NetworkX | MVP indicator relationship graph |
| **Live UI Updates** | Server-Sent Events (SSE) / WebSocket | Real-time processing events and dashboard updates |
| **Packaging** | Docker Compose | Reproducible local development and hackathon deployment |

### High-Level Architecture Diagram

```mermaid
flowchart LR
    UI["Analyst Dashboard (Frontend)"] -->|REST + SSE/WS| API["FastAPI Modular Monolith"]
    API -->|Read / Write| PG[("PostgreSQL (System of Record)")]
    API -->|Enqueue Tasks| REDIS[("Redis (Broker / Cache)")]
    API -->|Subscribe Events| REDIS

    subgraph Workers["Celery Workers"]
        W_DISC["Discovery & Lexical Worker"]
        W_ENRICH["Enrichment Worker (RDAP / DNS / CT / TI)"]
        W_CORE["Scoring, Temporal, Graph & Alert Worker"]
    end

    subgraph Isolated["Isolated Visual Sandbox Container"]
        W_VIS["Playwright + OpenCV Worker (No Internal Net / No Secrets / No Host Mounts)"]
    end

    REDIS --> W_DISC
    REDIS --> W_ENRICH
    REDIS --> W_CORE
    REDIS --> W_VIS

    W_DISC --> PG
    W_ENRICH --> PG
    W_CORE --> PG
    W_VIS -->|Sanitized Visual Evidence| PG

    W_ENRICH -->|Rate-limited HTTPS/DNS| EXT["External Providers (CT Logs, RDAP, DNS, TI Feeds)"]
    W_VIS -->|Egress-Filtered Public HTTP/S Only| PUB["Public Candidate Websites"]
```

### Architecture Rules
1. PostgreSQL is the sole durable system of record; Redis must never be the sole store for evidence or alerts.
2. All external providers are accessed through adapter interfaces enforcing timeouts, retries, exponential backoff, rate limits, and source attribution.
3. API requests must never block on slow external lookups.
4. Visual analysis runs in a hardened, isolated container with no access to internal networks, application secrets, or host filesystems.

---

## 12. Backend Module Design

The modular monolith is organized under `backend/app/modules/` with acyclic dependencies:

| Module | Responsibilities | Primary Data Ownership | Depends On |
| :--- | :--- | :--- | :--- |
| **1. `bank_registry`** | Manage verified banks, official domains, aliases, allowlists, reference assets | `Bank`, `OfficialDomain` | Core/DB |
| **2. `domain_normalization`** | Lowercase, trailing-dot strip, IDNA/Punycode decode/encode, PSL parsing, homoglyph skeleton | Pure functions / DTOs | None |
| **3. `domain_discovery`** | CT log ingestion, feed polling, permutation generation, candidate deduplication | `CandidateDomain`, `Observation` | `bank_registry`, `domain_normalization` |
| **4. `lexical_detection`** | Edit distance, RapidFuzz ratios, token/keyword checks, homoglyph detection | `Evidence` (lexical) | `domain_normalization`, `bank_registry` |
| **5. `intelligence_enrichment`** | Pluggable RDAP, DNS, CT-detail, and TI-feed adapters with failure/unavailable recording | `Evidence` (infra/TI) | Adapter interfaces |
| **6. `visual_analysis`** | Isolated Playwright screenshot capture, perceptual hashing, OpenCV structural similarity | `Evidence` (visual) | Isolated worker contract |
| **7. `risk_engine`** | Configurable ruleset evaluation, factor attribution, tier assignment, optional ML hook | `RiskAssessment` | `Evidence` read interface |
| **8. `temporal_intelligence`** | Track `first_seen`/`last_seen`, evidence deltas, score evolution timelines | Timeline queries / snapshots | `Observation`, `Evidence`, `RiskAssessment` |
| **9. `domain_correlation`** | Build NetworkX graphs over shared IPs, NS, cert fingerprints, and visual hashes | `Relationship` | `Evidence` read interface |
| **10. `alerting`** | Threshold evaluation, active-alert deduplication, notification adapter dispatch | `Alert` | `RiskAssessment`, Notification adapters |
| **11. `analyst_feedback`** | Disposition updates, notes, audit trail recording | `AnalystAction` | `Alert`, `CandidateDomain` |

---

## 13. Data Flow and Sequence Diagrams

### End-to-End 16-Step Processing Workflow
1. A discovery adapter observes a domain (e.g., CT log) or the permutation engine generates a candidate.
2. `domain_normalization` canonicalizes the domain (IDNA/Punycode, lowercase, trailing dot).
3. `bank_registry` checks official-domain allowlists (exact verified domains are excluded from alerting).
4. `domain_discovery` deduplicates against existing `CandidateDomain` records.
5. Persist `CandidateDomain` (if new) and immutable `Observation` in PostgreSQL.
6. Enqueue asynchronous Celery tasks for RDAP, DNS, certificate, and TI-feed enrichment.
7. `lexical_detection` computes similarity features against target bank domains and stores lexical `Evidence`.
8. If eligible and safe (valid DNS resolution, non-private IP), enqueue `visual_analysis` in the isolated worker.
9. Enrichment workers normalize provider outputs (or unavailable/timeout states) into timestamped `Evidence`.
10. `risk_engine` evaluates all available `Evidence` and computes score (0–100), tier, and factor breakdown.
11. Persist `RiskAssessment` with `ruleset_version` and contributing factor references.
12. `temporal_intelligence` records observation/score progression in the candidate's history.
13. `domain_correlation` updates `Relationship` edges in PostgreSQL / NetworkX for shared indicators.
14. `alerting` evaluates thresholds; creates or updates an `Alert` (suppressing duplicate active alerts).
15. Notification adapters dispatch permitted Email/SMS/Webhook notifications and publish SSE/WS events.
16. An analyst reviews the evidence, timeline, and graph in the UI and records a disposition via `analyst_feedback`.

### Sequence Diagram

```mermaid
sequenceDiagram
    participant Disc as Discovery Adapter
    participant Norm as Normalization & Registry
    participant DB as PostgreSQL
    participant Q as Celery / Redis
    participant Enrich as Enrichment & Visual Workers
    participant Risk as Risk, Temporal & Graph
    participant Alert as Alerting & SSE
    participant Analyst as SOC Analyst

    Disc->>Norm: Raw domain observation
    Norm->>DB: Check allowlist & deduplicate CandidateDomain
    DB-->>Norm: candidate_id
    Norm->>DB: Insert immutable Observation
    Norm->>Q: Enqueue lexical, RDAP, DNS, CT tasks
    Q->>Enrich: Execute async lookups (with timeouts/retries)
    Enrich->>DB: Store source-attributed Evidence (or unavailable)
    Enrich->>Q: Trigger visual analysis (if eligible) & scoring
    Q->>Risk: Evaluate Evidence & compute RiskAssessment
    Risk->>DB: Persist RiskAssessment, Timeline, Relationships
    Risk->>Alert: Evaluate alert threshold
    Alert->>DB: Create/deduplicate Alert
    Alert-->>Analyst: Push SSE event & notification
    Analyst->>DB: Inspect evidence & submit Disposition
```

---

## 14. Database Design

**Primary Store:** PostgreSQL 15+  
**Migration Strategy:** Alembic (`alembic upgrade head`) with versioned, forward-only migrations and seed fixtures clearly tagged `is_demo_data = true`.

### Core Schema Summary

1. **`banks`**
   - `id` (UUID, PK), `name` (VARCHAR, NOT NULL), `country_code` (CHAR(2), INDEX), `aliases` (JSONB), `status` (ENUM: `active`, `inactive`), `created_at`, `updated_at`.
2. **`official_domains`**
   - `id` (UUID, PK), `bank_id` (UUID, FK -> `banks.id`), `domain` (VARCHAR, UNIQUE, NOT NULL), `verification_source` (VARCHAR), `verified_at` (TIMESTAMPTZ), `is_allowlisted` (BOOLEAN, DEFAULT true), `created_at`, `updated_at`.
3. **`candidate_domains`**
   - `id` (UUID, PK), `normalized_domain` (VARCHAR, UNIQUE, NOT NULL, INDEX), `punycode_domain` (VARCHAR), `matched_bank_id` (UUID, FK -> `banks.id`, NULLABLE, INDEX), `lifecycle_status` (ENUM: `discovered`, `enriching`, `assessed`, `under_review`, `likely_benign`, `confirmed_impersonation`, `unresolved`), `is_demo_data` (BOOLEAN, DEFAULT false), `first_seen_at` (TIMESTAMPTZ, NOT NULL), `last_seen_at` (TIMESTAMPTZ, NOT NULL), `created_at`, `updated_at`.
4. **`observations`** *(Immutable)*
   - `id` (UUID, PK), `candidate_id` (UUID, FK -> `candidate_domains.id`, INDEX), `source` (VARCHAR, NOT NULL), `raw_domain` (VARCHAR, NOT NULL), `raw_reference` (JSONB), `observed_at` (TIMESTAMPTZ, NOT NULL, INDEX), `status` (VARCHAR), `created_at`.
5. **`evidence`** *(Append-only)*
   - `id` (UUID, PK), `candidate_id` (UUID, FK -> `candidate_domains.id`, INDEX), `signal_family` (ENUM: `lexical`, `registration`, `dns`, `certificate`, `visual`, `threat_intel`), `evidence_type` (VARCHAR, NOT NULL), `value` (JSONB, NOT NULL), `source` (VARCHAR, NOT NULL), `availability_status` (ENUM: `available`, `unavailable`, `timeout`, `error`), `confidence` (NUMERIC(3,2)), `observed_at` (TIMESTAMPTZ, NOT NULL), `created_at`.
6. **`risk_assessments`** *(Append-only)*
   - `id` (UUID, PK), `candidate_id` (UUID, FK -> `candidate_domains.id`, INDEX), `score` (INTEGER, CHECK 0..100), `tier` (ENUM: `informational`, `low`, `elevated`, `high`, `critical`), `factors` (JSONB, NOT NULL), `unavailable_checks` (JSONB), `ruleset_version` (VARCHAR, NOT NULL), `model_version` (VARCHAR, NULLABLE), `assessed_at` (TIMESTAMPTZ, NOT NULL, INDEX), `created_at`.
7. **`relationships`**
   - `id` (UUID, PK), `source_entity_type` (VARCHAR), `source_entity_id` (VARCHAR, INDEX), `target_entity_type` (VARCHAR), `target_entity_id` (VARCHAR, INDEX), `relation_type` (VARCHAR, NOT NULL), `provenance_source` (VARCHAR), `observed_at` (TIMESTAMPTZ), `created_at`.
   - Unique constraint on `(source_entity_id, target_entity_id, relation_type)`.
8. **`alerts`**
   - `id` (UUID, PK), `candidate_id` (UUID, FK -> `candidate_domains.id`, INDEX), `bank_id` (UUID, FK -> `banks.id`, INDEX), `risk_assessment_id` (UUID, FK -> `risk_assessments.id`), `severity` (ENUM: `elevated`, `high`, `critical`), `status` (ENUM: `open`, `acknowledged`, `under_review`, `resolved`, `suppressed`), `created_at`, `acknowledged_at`, `updated_at`.
   - Partial unique index on `(candidate_id, bank_id)` WHERE `status IN ('open', 'acknowledged', 'under_review')` to enforce active-alert deduplication.
9. **`analyst_actions`** *(Immutable audit log)*
   - `id` (UUID, PK), `alert_id` (UUID, FK -> `alerts.id`, NULLABLE), `candidate_id` (UUID, FK -> `candidate_domains.id`), `actor_id` (VARCHAR, NOT NULL), `action` (VARCHAR, NOT NULL), `disposition` (VARCHAR, NULLABLE), `note` (TEXT), `created_at` (TIMESTAMPTZ, NOT NULL).

---

## 15. API Specification

All endpoints are versioned under `/api/v1`, enforce JWT/OAuth2 RBAC (`admin`, `analyst`, `viewer`), validate inputs via Pydantic v2, and return consistent JSON errors (`{ "error": { "code", "message", "details", "request_id" } }`). List endpoints support cursor or `limit`/`offset` pagination.

### Endpoint Contract

| Method & Path | Role | Purpose |
| :--- | :--- | :--- |
| `POST /api/v1/banks` | `admin` | Create bank profile with aliases and country code |
| `GET /api/v1/banks` | `viewer+` | List and search bank profiles |
| `POST /api/v1/banks/{bank_id}/domains` | `admin` | Add verified official domain and verification metadata |
| `POST /api/v1/discovery/jobs` | `analyst+` | Trigger a discovery or permutation job (returns `202 Accepted` + `job_id`) |
| `GET /api/v1/domains` | `viewer+` | Search/filter candidate domains (by `bank_id`, `tier`, `status`, `is_demo_data`, `q`) |
| `GET /api/v1/domains/{domain_id}` | `viewer+` | Get candidate profile, matched bank, and latest `RiskAssessment` |
| `GET /api/v1/domains/{domain_id}/timeline` | `viewer+` | Get chronological observations, evidence additions, and score history |
| `GET /api/v1/domains/{domain_id}/evidence` | `viewer+` | Get all evidence items with source, availability status, and timestamps |
| `GET /api/v1/domains/{domain_id}/relationships` | `viewer+` | Get NetworkX graph nodes and edges with provenance |
| `GET /api/v1/alerts` | `viewer+` | List and filter alerts by severity, status, and bank |
| `PATCH /api/v1/alerts/{alert_id}` | `analyst+` | Acknowledge or update alert status |
| `POST /api/v1/alerts/{alert_id}/disposition` | `analyst+` | Record analyst disposition (`under_review`, `likely_benign`, `confirmed_impersonation`, `unresolved`) and notes |
| `GET /api/v1/events` | `viewer+` | Stream live processing and alert events via Server-Sent Events (SSE) |

---

## 16. Frontend Requirements

### Required Views (12 Screens)
1. **Executive Overview:** Monitored banks, active alerts by severity, risk-tier distribution, and recent activity.
2. **Global Threat Overview:** Worldwide bank-impersonation posture with country/bank filters.
3. **Bank Registry:** Manage verified bank profiles, aliases, official domains, and reference assets.
4. **Domain Discovery:** Live discovery monitor showing source, stage, timestamp, and job outcomes.
5. **Threat Investigation:** Candidate domain workspace showing matched bank, score breakdown, and disposition controls.
6. **Evidence Explorer:** Filterable table of lexical, RDAP, DNS, CT, visual, and TI evidence—explicitly showing `unavailable`/`timeout` checks.
7. **Temporal Intelligence Timeline:** Chronological view of `first_seen`, evidence additions, score changes, and alert triggers.
8. **Domain Relationship Graph:** Interactive graph of domains and shared infrastructure indicators with edge provenance.
9. **Alert Management:** Triage queue with severity, affected bank, candidate domain, status, and acknowledgement.
10. **Analyst Review:** Disposition form, investigation notes, and audit history.
11. **System Health & Provider Status:** Celery queue depth, worker status, and external adapter availability/latency.
12. **Configuration & Access Management:** RBAC roles, scoring thresholds, and notification channel settings.

### Design Direction
- **Clarity & Trust:** High-contrast, clinical cybersecurity aesthetic. No decorative gradients, fake statistics, or unverified threat claims.
- **Data Provenance:** Every metric and evidence row must originate from backend API responses; simulated/seeded records must display a visible `DEMO DATA` badge.

---

## 17. Risk Scoring Methodology

The MVP uses a deterministic, explainable **0–100 prioritization score** (not a calibrated probability of maliciousness).

### Signal Families
| Signal Family | Example Indicators | Analytical Interpretation |
| :--- | :--- | :--- |
| **Lexical** | Edit distance, homoglyphs, bank keyword + suspicious token (`login`, `secure`, `verify`) | Establishes candidate relevance to a bank |
| **Registration (RDAP)** | Very recent creation date (where reliably available) | Context only; never decisive alone |
| **DNS / Infrastructure** | Active A/AAAA/MX records, suspicious NS/hosting changes | Context and correlation |
| **Certificate (CT)** | Certificate issuance observation timestamp & SANs | Discovery/context; TLS presence is NOT malicious |
| **Visual** | Perceptual hash & OpenCV structural similarity to official bank page | Strong impersonation signal when verified |
| **Threat Intelligence** | Match in reputable external malicious-domain feed | Strong contextual signal subject to feed quality |

### Provisional Risk Tiers
| Score Range | Tier | Default Action |
| :--- | :--- | :--- |
| **0 – 24** | `Informational` | Log and monitor |
| **25 – 49** | `Low` | Retain in discovery index |
| **50 – 74** | `Elevated` | Queue for analyst review / optional alert |
| **75 – 89** | `High` | Generate high-priority alert |
| **90 – 100** | `Critical` | Generate critical alert & escalate |

*Thresholds are provisional and configurable via ruleset configuration.*

---

## 18. Temporal Intelligence

- Every `CandidateDomain` tracks `first_seen_at` and `last_seen_at`.
- New observations, evidence, and `RiskAssessment` rows are **appended**, never overwritten.
- The timeline endpoint merges observations, evidence additions, score deltas (e.g., `+25 due to new visual match`), and `AnalystAction` events into a single chronological audit stream.

---

## 19. Domain Correlation

- Built using **NetworkX** on top of PostgreSQL `relationships` and `evidence` tables.
- **Node Types:** `CandidateDomain`, `OfficialDomain`, `IPAddress`, `Nameserver`, `CertificateFingerprint`, `VisualAssetHash`.
- **Edge Types:** `RESOLVES_TO`, `USES_NS`, `SHARES_CERT`, `VISUALLY_SIMILAR_TO`, `TARGETS_BANK`.
- **Analytical Caveat:** Shared cloud IPs, CDN endpoints, or registrars are investigative clues—never proof of common ownership or coordinated malicious activity.

---

## 20. Alerting and Notifications

- **Threshold Evaluation:** Triggered automatically after each `RiskAssessment` is persisted.
- **Deduplication:** At most one active (`open`, `acknowledged`, `under_review`) alert per `(candidate_id, bank_id)` pair; subsequent score increases update the linked `risk_assessment_id` and escalate severity if needed without creating duplicate alerts.
- **Notification Adapters:** Pluggable interfaces for In-App (SSE), Email (SMTP/API), SMS, and Webhooks, with retry tracking and delivery status logging.

---

## 21. Security and Privacy

1. **Access Control & Secrets:** RBAC (`admin`, `analyst`, `viewer`), JWT/OAuth2 auth, environment-managed secrets (never in Git), TLS in transit.
2. **SSRF & DNS Rebinding Defenses:**
   - Validate and canonicalize all domain inputs before resolution.
   - Resolve DNS in a controlled pre-flight step and block private (`10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`), loopback (`127.0.0.0/8`, `::1`), link-local (`169.254.0.0/16`, `fe80::/10`), and reserved IP ranges.
   - Re-validate destination IPs on HTTP redirects and disable automatic redirects to blocked ranges.
3. **Isolated Visual Browser Worker:**
   - Runs Playwright in a separate Docker container on an isolated egress-only network with **zero access** to internal services, PostgreSQL, Redis, application secrets, or host filesystem mounts.
   - Strict CPU/memory/timeout limits and maximum response size caps.
   - **Strict Behavioral Rules:** Never submit credentials, click login/submit buttons, interact with payment forms, or download/execute files. Treat all fetched DOM/page content as untrusted data.
4. **Audit & Data Minimization:** All bank registry changes, alert updates, and analyst dispositions are logged in `analyst_actions`. Respect provider terms and minimize retention of raw page content.

---

## 22. Testing and Validation

- **Unit Tests:** Domain normalization (case, trailing dot, IDNA/Punycode), lexical similarity & homoglyphs, risk scoring determinism, alert deduplication.
- **Integration Tests:** RDAP/DNS/CT adapters (with mocked HTTP/DNS fixtures and timeout simulation), PostgreSQL persistence, Celery/Redis task execution.
- **Security Tests:** SSRF against `127.0.0.1` and `169.254.169.254`, DNS rebinding simulation, redirect-to-private-IP blocking, oversized response truncation, RBAC authorization enforcement.
- **Synthetic Benchmark Suite:** Typosquatting, homoglyphs, legitimate lookalikes (false-positive check), and provider failure resilience.
- **Reporting Rule:** Precision, recall, F1-score, false-positive rate, and latency may only be reported when measured against a documented labelled evaluation dataset, clearly separating synthetic benchmarks from real-world performance.

---

## 23. MVP Scope and Prioritization

| Priority | Scope | Definition of Done |
| :--- | :--- | :--- |
| **P0 (Essential MVP)** | Bank registry, candidate ingestion, normalization, deduplication, lexical detection, RDAP/DNS/CT enrichment, explainable risk scoring, investigation UI, timeline, alerts, analyst disposition | A synthetic candidate can be ingested, enriched, scored with explainable factors, alerted, and dispositioned end-to-end. |
| **P1 (Advanced)** | Isolated visual similarity (Playwright + OpenCV), NetworkX relationship graph, TI feed adapters, Email/SMS/Webhook notifications, investigation export, live SSE events | Controlled test demonstrates visual evidence, relationship graph, and live UI updates; provider failures are visible. |
| **P2 (Future)** | Supervised ML classifier (Scikit-learn/XGBoost), advanced campaign clustering, expanded global TI ecosystem | Implemented only after P0/P1 are stable and labelled validation data is available. |

---

## 24. Deployment Strategy

Packaged via **Docker Compose** (`docker-compose.yml`) with isolated network segments:
- `api`: FastAPI application container (internal + frontend network).
- `worker-default`: Celery workers for discovery, enrichment, scoring, correlation, and alerting.
- `worker-visual`: Hardened Playwright + OpenCV container on an isolated egress-only network (communicates results strictly via controlled queue/message payload, no DB/Redis secrets).
- `postgres`: PostgreSQL 15+ with persistent volume.
- `redis`: Redis 7+ broker/cache.
- `frontend`: Web dashboard served behind reverse proxy with TLS.

---

## 25. Monitoring and Observability

- Structured JSON logging across FastAPI and Celery workers with `request_id` and `candidate_id`.
- Health endpoints (`/health/live`, `/health/ready`) checking PostgreSQL and Redis connectivity.
- Tracked operational metrics: Celery queue depth per queue, external provider latency & error/timeout rates, risk-scoring execution latency, and alert delivery success rate.

---

## 26. Demo Workflow (Safe Synthetic Prototype)

Use a synthetic bank identity (e.g., *Meridian Global Bank*, `meridianglobalbank.example`) and non-operational test domains—**never** register or deploy deceptive domains targeting real institutions.

1. Select the synthetic bank profile and display its verified reference domain.
2. Inject/replay a synthetic suspicious domain observation (e.g., `mеridianglobalbank-secure.example` with a Cyrillic `е`).
3. Demonstrate IDNA/Punycode normalization (`xn--...`) and allowlist check.
4. Show lexical similarity breakdown (homoglyph + suspicious token).
5. Run permitted RDAP/DNS enrichment or clearly labelled `DEMO DATA` mocked fixtures.
6. Attach controlled visual-similarity evidence from a safe local test page.
7. Show evidence accumulation and the resulting explainable `RiskAssessment` score jump.
8. Open the Temporal Intelligence Timeline to inspect the score evolution.
9. Open the Domain Relationship Graph to inspect shared indicator edges.
10. Trigger and view the deduplicated `Alert` in the Alert Center.
11. Complete an analyst investigation and record a disposition with notes.

---

## 27. Acceptance Criteria

| Area | Acceptance Criteria |
| :--- | :--- |
| **Normalization** | Case, trailing-dot, and IDNA/Punycode fixtures produce deterministic canonical identities while preserving raw inputs. |
| **Lexical Detection** | Synthetic substitution, insertion, deletion, transposition, and homoglyph fixtures are detected and scored. |
| **False Positives** | Legitimate similar-name fixtures are never automatically marked `confirmed_impersonation`. |
| **Enrichment Resilience** | Provider timeouts/failures are recorded as `unavailable`/`timeout` evidence without crashing workers or erasing prior data. |
| **Deduplication** | Repeated observations do not create duplicate `CandidateDomain` rows or duplicate active `Alert` rows. |
| **Explainability** | Every `RiskAssessment` exposes contributing factors, evidence IDs, timestamps, unavailable checks, and `ruleset_version`. |
| **Security** | SSRF, private-IP, redirect, oversized-response, and browser-isolation tests pass. |
| **End-to-End** | A controlled candidate is ingested, enriched, assessed, alerted, and dispositioned through the UI. |

---

## 28. Risks and Mitigations

| Risk / Assumption | Mitigation |
| :--- | :--- |
| No single discovery source sees every newly registered domain. | Use modular multi-source adapters (CT, permutations, feeds) and document coverage limits. |
| External RDAP/CT/TI providers rate-limit or fail. | Enforce timeouts, retries with backoff, caching, and explicit `unavailable` evidence states. |
| Legitimate domains resemble banks or share cloud IPs. | Multi-signal scoring, explainable factors, non-attribution caveats, and mandatory human review. |
| Labelled phishing datasets may be scarce for ML. | Keep ML optional (P2); rely on transparent rules-based scoring for MVP. |
| Malicious websites may attempt browser exploits or SSRF. | Hardened isolated Playwright container, IP allow/block validation, no credentials/downloads. |

---

## 29. Success Metrics

*(Definitions for MVP and post-MVP measurement; no baseline claims are made prior to evaluation.)*
- **Candidate-to-Assessment Completion Rate:** % of ingested candidates reaching a completed initial `RiskAssessment`.
- **Median Detection-to-Assessment Latency:** Median time from `first_seen_at` to initial `RiskAssessment`.
- **Classification Metrics (on labelled evaluation set):** Precision, Recall, F1-score, and False-Positive Rate per risk tier.
- **Evidence Completeness:** % of alerts containing full source-attributed evidence and timestamps.
- **Analyst Triage Time:** Median time from alert creation to recorded analyst disposition.
- **Provider & Queue Health:** Adapter availability %, job failure rate, and p95 queue latency.

---

## 30. Future Roadmap

- **Phase 1 (Hackathon MVP — P0/P1):** Modular monolith, CT/RDAP/DNS/Lexical pipeline, PostgreSQL history, explainable risk engine, isolated visual worker, NetworkX graph, alert center, and investigation UI.
- **Phase 2 (Post-Hackathon Validation):** Labelled dataset curation, threshold calibration, precision/recall benchmarking, and expanded global CT/TI feeds.
- **Phase 3 (P2 Extensions):** Optional calibrated ML classifier (Scikit-learn/XGBoost), automated campaign clustering, and enterprise SIEM/SOAR integrations.

---

## 31. Glossary

- **Candidate Domain:** A normalized domain under monitoring or investigation by BANKSHIELD.
- **Certificate Transparency (CT):** Publicly auditable TLS certificate logs used for early domain discovery; certificate presence is not proof of maliciousness.
- **Disposition:** An analyst's recorded investigation outcome (`under_review`, `likely_benign`, `confirmed_impersonation`, `unresolved`).
- **Evidence:** A timestamped, source-attributed observation contributing context to a domain's risk assessment.
- **First Seen:** Earliest observation timestamp recorded by BANKSHIELD for a candidate domain.
- **IDNA / Punycode:** Internationalized Domain Names in Applications encoding (`xn--...`) representing Unicode characters in ASCII DNS labels.
- **Lookalike Domain:** A domain resembling a legitimate bank's domain or brand that may be used for impersonation.
- **RDAP:** Registration Data Access Protocol, the modern successor to WHOIS for querying domain registration metadata.
- **Risk Score:** A 0–100 prioritization score derived from accumulated evidence; not a calibrated probability of maliciousness.
