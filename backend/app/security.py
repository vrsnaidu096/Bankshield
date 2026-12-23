"""Security controls: RBAC dependencies and SSRF / private-IP / redirect defenses."""
import ipaddress
import socket
from dataclasses import dataclass
from typing import Literal
from urllib.parse import urlparse

from fastapi import Header, HTTPException, status

from app.config import settings

Role = Literal["admin", "analyst", "viewer"]
ROLE_RANK = {"viewer": 1, "analyst": 2, "admin": 3}


@dataclass
class Actor:
    actor_id: str
    role: Role


def get_current_actor(
    x_actor_id: str | None = Header(default="demo-analyst"),
    x_actor_role: str | None = Header(default=None),
) -> Actor:
    """Resolve the current RBAC actor from headers (or demo default when auth_enabled=False)."""
    role = (x_actor_role or settings.default_demo_role).lower()
    if role not in ROLE_RANK:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid role")
    if settings.auth_enabled and not x_actor_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing actor credentials")
    return Actor(actor_id=x_actor_id or "anonymous", role=role)  # type: ignore[arg-type]


def require_role(min_role: Role):
    def _checker(
        x_actor_id: str | None = Header(default="demo-analyst"),
        x_actor_role: str | None = Header(default=None),
    ) -> Actor:
        actor = get_current_actor(x_actor_id=x_actor_id, x_actor_role=x_actor_role)
        if ROLE_RANK[actor.role] < ROLE_RANK[min_role]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role '{actor.role}' lacks required '{min_role}' permission",
            )
        return actor

    return _checker


def is_forbidden_ip(ip_str: str) -> bool:
    """Return True if IP is private, loopback, link-local, multicast, or reserved."""
    try:
        ip = ipaddress.ip_address(ip_str)
    except ValueError:
        return True
    return (
        ip.is_private
        or ip.is_loopback
        or ip.is_link_local
        or ip.is_multicast
        or ip.is_reserved
        or ip.is_unspecified
    )


def validate_safe_public_url(url: str) -> str:
    """Validate URL scheme/host and reject SSRF targets (private/loopback/link-local IPs)."""
    parsed = urlparse(url.strip())
    if parsed.scheme not in ("http", "https"):
        raise ValueError(f"Disallowed URL scheme: {parsed.scheme}")
    host = parsed.hostname
    if not host:
        raise ValueError("URL missing hostname")

    # Direct IP literal check
    try:
        ipaddress.ip_address(host)
        if is_forbidden_ip(host):
            raise ValueError(f"Blocked non-public IP literal: {host}")
        return url
    except ValueError as exc:
        if "Blocked non-public IP" in str(exc):
            raise

    if host.lower() in ("localhost", "localhost.localdomain"):
        raise ValueError(f"Blocked local hostname: {host}")

    # Pre-flight DNS resolution check against DNS rebinding / internal targets
    try:
        infos = socket.getaddrinfo(host, None)
    except socket.gaierror as exc:
        raise ValueError(f"DNS resolution failed for {host}: {exc}") from exc

    resolved_ips = {info[4][0] for info in infos if info[4]}
    if not resolved_ips:
        raise ValueError(f"No IP addresses resolved for {host}")
    for ip_str in resolved_ips:
        if is_forbidden_ip(ip_str):
            raise ValueError(f"Blocked SSRF target IP {ip_str} for host {host}")
    return url
