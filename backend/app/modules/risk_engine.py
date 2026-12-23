"""Explainable Risk Engine: rules-based 0-100 prioritization scoring with factor attribution."""
from dataclasses import dataclass
from typing import Any

from app.config import settings
from app.models import Evidence


@dataclass
class RiskResult:
    score: int
    tier: str
    factors: list[dict[str, Any]]
    unavailable_checks: list[dict[str, Any]]
    ruleset_version: str


def score_to_tier(score: int) -> str:
    if score >= 90:
        return "critical"
    if score >= 75:
        return "high"
    if score >= 50:
        return "elevated"
    if score >= 25:
        return "low"
    return "informational"


def evaluate_risk(evidence_items: list[Evidence]) -> RiskResult:
    """Compute an explainable 0-100 prioritization score from accumulated Evidence."""
    score = 0
    factors: list[dict[str, Any]] = []
    unavailable: list[dict[str, Any]] = []

    for ev in evidence_items:
        if ev.availability_status != "available":
            unavailable.append({
                "evidence_id": str(ev.id),
                "signal_family": ev.signal_family,
                "source": ev.source,
                "status": ev.availability_status,
            })
            continue

        val = ev.value or {}

        if ev.signal_family == "lexical":
            sim = float(val.get("similarity_score", 0.0))
            if sim >= 85:
                pts = 35
                score += pts
                factors.append({"evidence_id": str(ev.id), "family": "lexical", "points": pts, "reason": f"High lexical similarity ({sim}%)"})
            elif sim >= 65:
                pts = 20
                score += pts
                factors.append({"evidence_id": str(ev.id), "family": "lexical", "points": pts, "reason": f"Moderate lexical similarity ({sim}%)"})

            if val.get("homoglyph_detected") or val.get("punycode_detected"):
                pts = 20
                score += pts
                factors.append({"evidence_id": str(ev.id), "family": "lexical", "points": pts, "reason": "IDNA/Punycode or homoglyph characters detected"})

            tokens = val.get("suspicious_tokens") or []
            if tokens:
                pts = min(15, 8 + 3 * len(tokens))
                score += pts
                factors.append({"evidence_id": str(ev.id), "family": "lexical", "points": pts, "reason": f"Suspicious banking/auth tokens: {', '.join(tokens)}"})

        elif ev.signal_family == "registration":
            age = val.get("domain_age_days")
            if isinstance(age, int) and age <= 30:
                pts = 15
                score += pts
                factors.append({"evidence_id": str(ev.id), "family": "registration", "points": pts, "reason": f"Recently registered domain ({age} days old)"})

        elif ev.signal_family == "dns":
            recs = val.get("records") or {}
            if recs.get("A") or recs.get("AAAA"):
                pts = 10
                score += pts
                factors.append({"evidence_id": str(ev.id), "family": "dns", "points": pts, "reason": "Domain resolves to active IP infrastructure"})

        elif ev.signal_family == "certificate":
            if (val.get("certificate_count") or 0) > 0:
                pts = 5
                score += pts
                factors.append({"evidence_id": str(ev.id), "family": "certificate", "points": pts, "reason": "TLS certificate observed in Certificate Transparency logs"})

        elif ev.signal_family == "visual":
            vsim = float(val.get("visual_similarity") or 0.0)
            if vsim >= 0.80:
                pts = 25
                score += pts
                factors.append({"evidence_id": str(ev.id), "family": "visual", "points": pts, "reason": f"High visual similarity to official reference ({vsim:.2f})"})

        elif ev.signal_family == "threat_intel":
            if val.get("matched"):
                pts = 25
                score += pts
                factors.append({"evidence_id": str(ev.id), "family": "threat_intel", "points": pts, "reason": f"Matched external threat-intel feed ({ev.source})"})

    capped_score = max(0, min(100, score))
    return RiskResult(
        score=capped_score,
        tier=score_to_tier(capped_score),
        factors=factors,
        unavailable_checks=unavailable,
        ruleset_version=settings.ruleset_version,
    )
