from celery import Celery

from app.core.config import get_settings

settings = get_settings()

celery_app = Celery(
    "auto_test_platform",
    broker=settings.redis_url,
    backend=settings.redis_url,
)
celery_app.conf.task_default_queue = "default"
celery_app.conf.task_routes = {
    "app.tasks.ai_tasks.*": {"queue": "ai"},
    "app.tasks.execution_tasks.*": {"queue": "execution"},
    "app.tasks.bug_tasks.*": {"queue": "sync"},
    "app.tasks.report_tasks.*": {"queue": "report"},
    "app.tasks.sync_tasks.*": {"queue": "sync"},
}
