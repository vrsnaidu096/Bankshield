"""Intelligence enrichment adapters (RDAP, DNS, Certificate Transparency) with explicit unavailable states."""
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

import dns.exception
import dns.resolver
import httpx

from app.config import settings
from app.security import is_forbidden_ip


@dataclass
class EnrichmentResult:
    signal_family: str
    evidence_type: str
    value: dict[str, Any]
    source: str
    availability_status: str  # available | unavailable | timeout | error
    confidence: float = 0.8


def enrich_dns(domain: str) -> EnrichmentResult:
    """Resolve A, AAAA, NS, and MX records via dnspython with timeout and private-IP flagging."""
    if not settings.dns_enabled:
        return EnrichmentResult("dns", "dns_records", {"reason": "disabled_by_config"}, "dnspython", "unavailable", 0.0)

    resolver = dns.resolver.Resolver()
    resolver.lifetime = settings.dns_timeout_seconds
    records: dict[str, list[str]] = {}
    private_ips: list[str] = []

    try:
        for rtype in ("A", "AAAA", "NS", "MX"):
            try:
                ans = resolver.resolve(domain, rtype)
                vals = [str(r).rstrip(".") for r in ans]
                records[rtype] = vals
                if rtype in ("A", "AAAA"):
                    for ip in vals:
                        if is_forbidden_ip(ip):
                            private_ips.append(ip)
            except (dns.resolver.NoAnswer, dns.resolver.NXDOMAIN, dns.resolver.NoNameservers):
                records[rtype] = []
        return EnrichmentResult(
            signal_family="dns",
            evidence_type="dns_records",
            value={"records": records, "private_ip_detected": bool(private_ips), "private_ips": private_ips},
            source="dns_resolver",
            availability_status="available",
            confidence=0.9,
        )
    except dns.exception.Timeout:
        return EnrichmentResult("dns", "dns_records", {"error": "DNS lookup timed out"}, "dns_resolver", "timeout", 0.0)
    except Exception as exc:
        return EnrichmentResult("dns", "dns_records", {"error": str(exc)}, "dns_resolver", "error", 0.0)


def enrich_rdap(domain: str) -> EnrichmentResult:
    """Query public RDAP bootstrap (rdap.org) with strict timeout and graceful unavailability."""
    if not settings.rdap_enabled:
        return EnrichmentResult("registration", "rdap_record", {"reason": "disabled_by_config"}, "rdap.org", "unavailable", 0.0)

    url = f"https://rdap.org/domain/{domain}"
    try:
        with httpx.Client(timeout=settings.http_timeout_seconds, follow_redirects=True) as client:
            resp = client.get(url, headers={"Accept": "application/rdap+json"})
            if resp.status_code == 404:
                return EnrichmentResult("registration", "rdap_record", {"status": "not_found"}, "rdap.org", "unavailable", 0.0)
            resp.raise_for_status()
            data = resp.json()

        events = {e.get("eventAction"): e.get("eventDate") for e in data.get("events", []) if isinstance(e, dict)}
        created_str = events.get("registration")
        age_days: int | None = None
        if created_str:
            try:
                created_dt = datetime.fromisoformat(created_str.replace("Z", "+00:00"))
                age_days = max(0, (datetime.now(timezone.utc) - created_dt).days)
            except ValueError:
                pass

        return EnrichmentResult(
            signal_family="registration",
            evidence_type="rdap_record",
            value={
                "handle": data.get("handle"),
                "status": data.get("status", []),
                "registration_date": created_str,
                "expiration_date": events.get("expiration"),
                "domain_age_days": age_days,
            },
            source="rdap.org",
            availability_status="available",
            confidence=0.85,
        )
    except httpx.TimeoutException:
        return EnrichmentResult("registration", "rdap_record", {"error": "RDAP request timed out"}, "rdap.org", "timeout", 0.0)
    except Exception as exc:
        return EnrichmentResult("registration", "rdap_record", {"error": str(exc)}, "rdap.org", "unavailable", 0.0)


def enrich_ct_logs(domain: str) -> EnrichmentResult:
    """Query crt.sh Certificate Transparency adapter with strict timeout."""
    if not settings.ct_enabled:
        return EnrichmentResult("certificate", "ct_observation", {"reason": "disabled_by_config"}, "crt.sh", "unavailable", 0.0)

    url = f"https://crt.sh/?q={domain}&output=json"
    try:
        with httpx.Client(timeout=settings.http_timeout_seconds) as client:
            resp = client.get(url)
            if resp.status_code != 200:
                return EnrichmentResult("certificate", "ct_observation", {"http_status": resp.status_code}, "crt.sh", "unavailable", 0.0)
            entries = resp.json() if resp.text.strip().startswith("[") else []
            latest = entries[0] if entries else {}
            return EnrichmentResult(
                signal_family="certificate",
                evidence_type="ct_observation",
                value={
                    "certificate_count": len(entries),
                    "latest_issuer": latest.get("issuer_name"),
                    "not_before": latest.get("not_before"),
                    "serial_number": latest.get("serial_number"),
                },
                source="crt.sh",
                availability_status="available" if entries else "unavailable",
                confidence=0.8 if entries else 0.0,
            )
    except httpx.TimeoutException:
        return EnrichmentResult("certificate", "ct_observation", {"error": "CT lookup timed out"}, "crt.sh", "timeout", 0.0)
    except Exception as exc:
        return EnrichmentResult("certificate", "ct_observation", {"error": str(exc)}, "crt.sh", "unavailable", 0.0)
