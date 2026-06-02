from app.tasks.celery_app import celery_app


@celery_app.task(name="app.tasks.execution_tasks.run_execution_plan")
def run_execution_plan(plan_id: int) -> dict:
    return {"plan_id": plan_id, "status": "QUEUED"}
