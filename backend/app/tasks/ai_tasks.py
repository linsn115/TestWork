from app.tasks.celery_app import celery_app


@celery_app.task(name="app.tasks.ai_tasks.generate_test_points")
def generate_test_points(requirement_version_id: int) -> dict:
    return {"requirement_version_id": requirement_version_id, "status": "QUEUED"}


@celery_app.task(name="app.tasks.ai_tasks.generate_test_cases")
def generate_test_cases(test_point_version_id: int) -> dict:
    return {"test_point_version_id": test_point_version_id, "status": "QUEUED"}
