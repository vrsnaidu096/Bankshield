"""Domain normalization, IDNA/Punycode, public-suffix, and homoglyph skeleton module."""
from dataclasses import dataclass

import idna
from publicsuffix2 import PSL_FILE, PublicSuffixList

with open(PSL_FILE, "r", encoding="utf-8") as _psl_fh:
    _PSL = PublicSuffixList(psl_file=_psl_fh, idna=True)

# Common confusable homoglyph map (Cyrillic/Greek/digits -> ASCII)
HOMOGLYPH_MAP = str.maketrans({
    "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "х": "x", "у": "y",
    "і": "i", "ј": "j", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b",
    "α": "a", "ε": "e", "ο": "o", "ρ": "p", "ι": "i", "κ": "k",
    "0": "o", "1": "l", "3": "e", "4": "a", "5": "s", "8": "b",
})


@dataclass(frozen=True)
class NormalizedDomain:
    raw: str
    normalized: str
    punycode: str
    registrable_domain: str
    label_without_tld: str
    has_non_ascii: bool
    has_punycode: bool
    skeleton: str


def normalize_domain(raw_domain: str) -> NormalizedDomain:
    """Canonicalize a domain name while preserving IDNA/Punycode and homoglyph signals."""
    cleaned = raw_domain.strip().lower().rstrip(".")
    # Strip protocol or path if accidentally passed
    if "://" in cleaned:
        cleaned = cleaned.split("://", 1)[1]
    cleaned = cleaned.split("/", 1)[0].split(":", 1)[0].strip(".")

    if not cleaned:
        raise ValueError("Empty domain after normalization")

    has_non_ascii = any(ord(ch) > 127 for ch in cleaned)

    try:
        if cleaned.startswith("xn--") or ".xn--" in cleaned:
            punycode = cleaned
            unicode_domain = idna.decode(cleaned)
        else:
            punycode = idna.encode(cleaned, uts46=True).decode("ascii")
            unicode_domain = idna.decode(punycode)
    except idna.IDNAError:
        punycode = cleaned.encode("ascii", errors="ignore").decode("ascii") or cleaned
        unicode_domain = cleaned

    has_punycode = punycode != unicode_domain or "xn--" in punycode
    sld = _PSL.get_sld(punycode)
    if sld and "." in sld:
        registrable = sld
    elif "." in punycode:
        parts = punycode.rsplit(".", 2)
        registrable = ".".join(parts[-2:])
    else:
        registrable = punycode
    label_without_tld = registrable.split(".", 1)[0]
    skeleton = unicode_domain.translate(HOMOGLYPH_MAP)

    return NormalizedDomain(
        raw=raw_domain,
        normalized=unicode_domain,
        punycode=punycode,
        registrable_domain=registrable,
        label_without_tld=label_without_tld,
        has_non_ascii=has_non_ascii,
        has_punycode=has_punycode,
        skeleton=skeleton,
    )
