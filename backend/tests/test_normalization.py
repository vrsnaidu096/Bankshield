"""Unit tests for domain normalization, trailing-dot, case, and IDNA/Punycode."""
from app.modules.domain_normalization import normalize_domain


def test_case_and_trailing_dot_normalization():
    res = normalize_domain("  HTTPS://Secure.MeridianBank.EXAMPLE./login  ")
    assert res.normalized == "secure.meridianbank.example"
    assert res.punycode == "secure.meridianbank.example"
    assert res.has_punycode is False


def test_idna_punycode_roundtrip():
    # Cyrillic 'е' in meridian
    res = normalize_domain("mеridianbank.example")
    assert res.has_non_ascii is True
    assert res.has_punycode is True
    assert res.punycode.startswith("xn--")
    assert "meridianbank.example" in res.skeleton

    # Decoding punycode back produces consistent canonical representation
    res2 = normalize_domain(res.punycode)
    assert res2.normalized == res.normalized
    assert res2.punycode == res.punycode
