"""Pytest configuration using an isolated SQLite test database."""
import os
import sys
from pathlib import Path

os.environ["DATABASE_URL"] = "sqlite:///./test_bankshield.db"
os.environ["CELERY_TASK_ALWAYS_EAGER"] = "true"
os.environ["RDAP_ENABLED"] = "false"
os.environ["DNS_ENABLED"] = "false"
os.environ["CT_ENABLED"] = "false"

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

import asyncio
import httpx
import pytest

from app.database import Base, SessionLocal, engine
from app.main import app


class SyncASGIClient:
    """Lightweight sync wrapper over httpx.AsyncClient(ASGITransport) to avoid BlockingPortal hangs."""

    def _request(self, method: str, url: str, **kwargs):
        async def _call():
            async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as ac:
                return await ac.request(method, url, **kwargs)

        return asyncio.run(_call())

    def get(self, url: str, **kwargs):
        return self._request("GET", url, **kwargs)

    def post(self, url: str, **kwargs):
        return self._request("POST", url, **kwargs)

    def patch(self, url: str, **kwargs):
        return self._request("PATCH", url, **kwargs)


@pytest.fixture(autouse=True)
def reset_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def db():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture()
def client():
    return SyncASGIClient()
