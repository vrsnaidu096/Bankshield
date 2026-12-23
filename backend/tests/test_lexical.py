"""Unit tests for lexical similarity, homoglyph, and token detection."""
from app.models import Bank, OfficialDomain
from app.modules.lexical_detection import analyze_lexical_similarity


def _make_bank():
    bank = Bank(name="Nordic Trust Bank", country_code="SE", aliases=["NordicTrust"])
    bank.official_domains = [OfficialDomain(domain="nordictrustbank.example")]
    return bank


def test_typosquat_and_token_detection():
    bank = _make_bank()
    res = analyze_lexical_similarity("nordictrustbnk-login.example", [bank])
    assert res.matched_bank is bank
    assert res.similarity_score >= 80.0
    assert "login" in res.suspicious_tokens
    assert "suspicious_auth_or_banking_tokens" in res.indicators


def test_homoglyph_detection():
    bank = _make_bank()
    res = analyze_lexical_similarity("nоrdictrustbank.example", [bank])  # Cyrillic 'о'
    assert res.matched_bank is bank
    assert res.homoglyph_detected is True
    assert res.punycode_detected is True
    assert "idna_punycode_or_homoglyph" in res.indicators


def test_unrelated_domain_not_matched():
    bank = _make_bank()
    res = analyze_lexical_similarity("fresh-bakery-shop.example", [bank])
    assert res.matched_bank is None
    assert res.similarity_score < 55.0
