from app.tasks.celery_app import celery_app


@celery_app.task(name="app.tasks.sync_tasks.sync_bug")
def sync_bug(bug_id: int) -> dict:
    return {"bug_id": bug_id, "status": "QUEUED"}
