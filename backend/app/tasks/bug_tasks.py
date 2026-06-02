from app.tasks.celery_app import celery_app


@celery_app.task(name="app.tasks.bug_tasks.auto_create_bug")
def auto_create_bug(case_result_id: int) -> dict:
    return {"case_result_id": case_result_id, "status": "QUEUED"}
