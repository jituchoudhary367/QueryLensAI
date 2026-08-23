from celery import Celery
import os

# Set default settings module
os.environ.setdefault('FASTAPI_CONFIG', 'backend.core.config')

celery_app = Celery(
    "querylens_worker",
    broker=os.environ.get("REDIS_URL", "redis://localhost:6379/0"),
    backend=os.environ.get("REDIS_URL", "redis://localhost:6379/0")
)

celery_app.conf.task_routes = {
    "backend.workers.long_running_queries.execute_query_task": "main-queue",
    "backend.workers.dashboard_generation.generate_dashboard_task": "dashboard-queue"
}

# Auto-discover tasks
celery_app.autodiscover_tasks([
    'backend.workers.long_running_queries', 
    'backend.workers.dashboard_generation', 
    'backend.workers.dataset_refresh'
])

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
