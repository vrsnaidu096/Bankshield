"""API v1 router aggregation."""
from fastapi import APIRouter

from app.api.v1 import alerts, banks, discovery, domains, events

api_v1_router = APIRouter(prefix="/api/v1")
api_v1_router.include_router(banks.router)
api_v1_router.include_router(discovery.router)
api_v1_router.include_router(domains.router)
api_v1_router.include_router(alerts.router)
api_v1_router.include_router(events.router)
