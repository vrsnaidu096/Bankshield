"""Celery application configuration."""
from celery import Celery

from app.config import settings

celery_app = Celery(
    "bankshield",
    broker=settings.redis_url,
    backend=settings.redis_url,
)

celery_app.conf.update(
    task_always_eager=settings.celery_task_always_eager,
    task_eager_propagates=True,
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    task_routes={
        "app.workers.tasks.process_candidate_pipeline": {"queue": "enrichment"},
    },
)
