"""Isolated visual worker entrypoint (runs inside worker-visual container without DB secrets)."""
import os
from celery import Celery

from visual_analysis import capture_and_compare_safe

broker_url = os.environ.get("CELERY_BROKER_URL", "redis://redis:6379/0")
visual_celery = Celery("bankshield_visual", broker=broker_url, backend=broker_url)


@visual_celery.task(name="visual_worker.analyze_url")
def analyze_url(url: str, reference_dhash: str | None = None) -> dict:
    return capture_and_compare_safe(url=url, reference_dhash=reference_dhash)
