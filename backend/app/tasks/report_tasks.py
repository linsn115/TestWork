from app.tasks.celery_app import celery_app


@celery_app.task(name="app.tasks.report_tasks.generate_report")
def generate_report(report_id: int) -> dict:
    return {"report_id": report_id, "status": "QUEUED"}
