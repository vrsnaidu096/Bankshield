"""Lexical detection module using RapidFuzz and homoglyph/token analysis."""
from dataclasses import dataclass
from typing import Any

from rapidfuzz import fuzz
from rapidfuzz.distance import Levenshtein

from app.models import Bank
from app.modules.domain_normalization import normalize_domain

SUSPICIOUS_TOKENS = (
    "login", "signin", "verify", "secure", "account", "update",
    "auth", "otp", "banking", "online", "support", "portal", "pay",
)


@dataclass
class LexicalMatchResult:
    matched_bank: Bank | None
    matched_official_domain: str | None
    similarity_score: float
    edit_distance: int | None
    homoglyph_detected: bool
    punycode_detected: bool
    suspicious_tokens: list[str]
    indicators: list[str]

    def to_evidence_value(self) -> dict[str, Any]:
        return {
            "matched_official_domain": self.matched_official_domain,
            "similarity_score": round(self.similarity_score, 2),
            "edit_distance": self.edit_distance,
            "homoglyph_detected": self.homoglyph_detected,
            "punycode_detected": self.punycode_detected,
            "suspicious_tokens": self.suspicious_tokens,
            "indicators": self.indicators,
        }


def analyze_lexical_similarity(candidate_domain: str, banks: list[Bank]) -> LexicalMatchResult:
    """Compare candidate domain against all registered banks' official domains and aliases."""
    cand = normalize_domain(candidate_domain)
    cand_label = cand.label_without_tld
    cand_skeleton_label = normalize_domain(cand.skeleton).label_without_tld if "." in cand.skeleton else cand.skeleton

    best_bank: Bank | None = None
    best_official: str | None = None
    best_ratio = 0.0
    best_dist: int | None = None
    homoglyph_hit = False

    for bank in banks:
        targets: list[str] = [od.domain for od in bank.official_domains]
        for alias in bank.aliases or []:
            targets.append(f"{alias.lower().replace(' ', '')}.com")

        for target in targets:
            t_norm = normalize_domain(target)
            t_label = t_norm.label_without_tld

            raw_ratio = fuzz.ratio(cand_label, t_label)
            skel_ratio = fuzz.ratio(cand_skeleton_label, t_label)
            token_contained = t_label in cand_label and len(t_label) >= 4
            effective_ratio = max(raw_ratio, skel_ratio, 86.0 if token_contained else 0.0)

            if effective_ratio > best_ratio:
                best_ratio = effective_ratio
                best_bank = bank
                best_official = t_norm.normalized
                best_dist = Levenshtein.distance(cand_skeleton_label, t_label)
                homoglyph_hit = (cand.has_non_ascii or cand.has_punycode) and (skel_ratio > raw_ratio or cand.skeleton != cand.normalized)

    found_tokens = [tok for tok in SUSPICIOUS_TOKENS if tok in cand_label]
    indicators: list[str] = []
    if best_ratio >= 80:
        indicators.append("high_lexical_similarity")
    elif best_ratio >= 65:
        indicators.append("moderate_lexical_similarity")
    if best_dist is not None and 1 <= best_dist <= 2:
        indicators.append("low_edit_distance_typo")
    if homoglyph_hit or cand.has_punycode:
        indicators.append("idna_punycode_or_homoglyph")
    if found_tokens:
        indicators.append("suspicious_auth_or_banking_tokens")

    return LexicalMatchResult(
        matched_bank=best_bank if best_ratio >= 55.0 else None,
        matched_official_domain=best_official if best_ratio >= 55.0 else None,
        similarity_score=best_ratio,
        edit_distance=best_dist,
        homoglyph_detected=homoglyph_hit,
        punycode_detected=cand.has_punycode,
        suspicious_tokens=found_tokens,
        indicators=indicators,
    )
