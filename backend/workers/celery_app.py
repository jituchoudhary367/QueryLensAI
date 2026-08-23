from celery import Celery
import os

redis_url = os.environ.get("REDIS_URL", "redis://localhost:6379/0")

celery_app = Celery(
    "querylens_workers",
    broker=redis_url,
    backend=redis_url,
    include=["backend.workers.long_running_queries"]
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    # Hard ceiling for execution (e.g. 5 minutes)
    task_time_limit=300,
    task_soft_time_limit=290
)
