from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.common import PaginatedPayload, ResponseEnvelope
from app.schemas.module import ModuleSummary
from app.schemas.project import ProjectCreateRequest, ProjectUpdateRequest
from app.schemas.project_resource_commands import (
    EnvironmentCreateRequest,
    EnvironmentUpdateRequest,
    ModuleCreateRequest,
    ModuleUpdateRequest,
    ReleaseCreateRequest,
    ReleaseUpdateRequest,
)
from app.schemas.project_resources import EnvironmentSummary, ReleaseSummary
from app.services.projects import (
    create_project_environment as create_project_environment_service,
    create_project_module as create_project_module_service,
    create_project_release as create_project_release_service,
    create_project as create_project_service,
    delete_project_environment as delete_project_environment_service,
    delete_project_module as delete_project_module_service,
    delete_project_release as delete_project_release_service,
    get_project as get_project_service,
    list_project_environments as list_project_environments_service,
    list_project_modules as list_project_modules_service,
    list_project_releases as list_project_releases_service,
    list_projects as list_projects_service,
    update_project_environment as update_project_environment_service,
    update_project_module as update_project_module_service,
    update_project_release as update_project_release_service,
    update_project as update_project_service,
)

router = APIRouter()


@router.get("", response_model=ResponseEnvelope)
async def list_projects(
    status: str | None = None, owner_id: int | None = None, db: Session = Depends(get_db)
) -> ResponseEnvelope:
    items = list_projects_service(db, status=status, owner_id=owner_id)
    payload = PaginatedPayload(items=items, total=len(items), page=1, page_size=20)
    return ResponseEnvelope.ok(payload)


@router.post("", response_model=ResponseEnvelope)
async def create_project_endpoint(
    payload: ProjectCreateRequest, db: Session = Depends(get_db)
) -> ResponseEnvelope:
    return ResponseEnvelope.ok(create_project_service(db, payload.model_dump()))


@router.get("/{project_id}", response_model=ResponseEnvelope)
async def get_project_detail(project_id: int, db: Session = Depends(get_db)) -> ResponseEnvelope:
    return ResponseEnvelope.ok(get_project_service(db, project_id))


@router.get("/{project_id}/releases", response_model=ResponseEnvelope)
async def list_project_releases(project_id: int, db: Session = Depends(get_db)) -> ResponseEnvelope:
    items = [ReleaseSummary(**item) for item in list_project_releases_service(db, project_id)]
    return ResponseEnvelope.ok(items)


@router.post("/{project_id}/releases", response_model=ResponseEnvelope)
async def create_project_release(
    project_id: int, payload: ReleaseCreateRequest, db: Session = Depends(get_db)
) -> ResponseEnvelope:
    return ResponseEnvelope.ok(create_project_release_service(db, project_id, payload.model_dump()))


@router.delete("/{project_id}/releases/{release_id}", response_model=ResponseEnvelope)
async def delete_project_release(project_id: int, release_id: int, db: Session = Depends(get_db)) -> ResponseEnvelope:
    delete_project_release_service(db, project_id, release_id)
    return ResponseEnvelope.ok(message="deleted")


@router.patch("/{project_id}/releases/{release_id}", response_model=ResponseEnvelope)
async def update_project_release(
    project_id: int, release_id: int, payload: ReleaseUpdateRequest, db: Session = Depends(get_db)
) -> ResponseEnvelope:
    return ResponseEnvelope.ok(
        update_project_release_service(db, project_id, release_id, payload.model_dump(exclude_none=True))
    )


@router.get("/{project_id}/environments", response_model=ResponseEnvelope)
async def list_project_environments(project_id: int, db: Session = Depends(get_db)) -> ResponseEnvelope:
    items = [EnvironmentSummary(**item) for item in list_project_environments_service(db, project_id)]
    return ResponseEnvelope.ok(items)


@router.post("/{project_id}/environments", response_model=ResponseEnvelope)
async def create_project_environment(
    project_id: int, payload: EnvironmentCreateRequest, db: Session = Depends(get_db)
) -> ResponseEnvelope:
    return ResponseEnvelope.ok(create_project_environment_service(db, project_id, payload.model_dump()))


@router.delete("/{project_id}/environments/{environment_id}", response_model=ResponseEnvelope)
async def delete_project_environment(
    project_id: int, environment_id: int, db: Session = Depends(get_db)
) -> ResponseEnvelope:
    delete_project_environment_service(db, project_id, environment_id)
    return ResponseEnvelope.ok(message="deleted")


@router.patch("/{project_id}/environments/{environment_id}", response_model=ResponseEnvelope)
async def update_project_environment(
    project_id: int,
    environment_id: int,
    payload: EnvironmentUpdateRequest,
    db: Session = Depends(get_db),
) -> ResponseEnvelope:
    return ResponseEnvelope.ok(
        update_project_environment_service(
            db, project_id, environment_id, payload.model_dump(exclude_none=True)
        )
    )


@router.get("/{project_id}/modules", response_model=ResponseEnvelope)
async def list_project_modules(project_id: int, db: Session = Depends(get_db)) -> ResponseEnvelope:
    items = [ModuleSummary(**item) for item in list_project_modules_service(db, project_id)]
    return ResponseEnvelope.ok(items)


@router.post("/{project_id}/modules", response_model=ResponseEnvelope)
async def create_project_module(
    project_id: int, payload: ModuleCreateRequest, db: Session = Depends(get_db)
) -> ResponseEnvelope:
    return ResponseEnvelope.ok(create_project_module_service(db, project_id, payload.model_dump()))


@router.delete("/{project_id}/modules/{module_id}", response_model=ResponseEnvelope)
async def delete_project_module(project_id: int, module_id: int, db: Session = Depends(get_db)) -> ResponseEnvelope:
    delete_project_module_service(db, project_id, module_id)
    return ResponseEnvelope.ok(message="deleted")


@router.patch("/{project_id}/modules/{module_id}", response_model=ResponseEnvelope)
async def update_project_module(
    project_id: int, module_id: int, payload: ModuleUpdateRequest, db: Session = Depends(get_db)
) -> ResponseEnvelope:
    return ResponseEnvelope.ok(
        update_project_module_service(db, project_id, module_id, payload.model_dump(exclude_none=True))
    )


@router.put("/{project_id}", response_model=ResponseEnvelope)
async def update_project_detail(
    project_id: int, payload: ProjectUpdateRequest, db: Session = Depends(get_db)
) -> ResponseEnvelope:
    return ResponseEnvelope.ok(
        update_project_service(db, project_id, payload.model_dump(exclude_none=True))
    )
