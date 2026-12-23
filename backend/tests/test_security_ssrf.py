"""Security tests for SSRF, private/loopback/link-local IP blocking, and RBAC."""
import pytest

from app.security import is_forbidden_ip, validate_safe_public_url


def test_forbidden_ips_blocked():
    assert is_forbidden_ip("127.0.0.1") is True
    assert is_forbidden_ip("10.0.0.5") is True
    assert is_forbidden_ip("172.16.0.1") is True
    assert is_forbidden_ip("192.168.1.10") is True
    assert is_forbidden_ip("169.254.169.254") is True
    assert is_forbidden_ip("::1") is True
    assert is_forbidden_ip("93.184.216.34") is False


def test_ssrf_url_validation_blocks_localhost_and_metadata():
    for bad in (
        "http://127.0.0.1:8000/admin",
        "http://169.254.169.254/latest/meta-data/",
        "http://localhost/internal",
        "file:///etc/passwd",
    ):
        with pytest.raises(ValueError):
            validate_safe_public_url(bad)


def test_rbac_blocks_viewer_from_mutations(client):
    resp = client.post(
        "/api/v1/banks",
        json={"name": "Unauthorized Bank", "country_code": "US", "official_domains": ["unauth.example"]},
        headers={"x-actor-role": "viewer"},
    )
    assert resp.status_code == 403
