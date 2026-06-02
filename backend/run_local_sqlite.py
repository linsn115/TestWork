import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

os.environ['DATABASE_URL'] = 'sqlite://'

from app.db.models.base import Base
import app.db.models  # noqa: F401
from app.main import app
from app.api.deps import get_db
from app.services.projects import seed_projects
from app.services.requirements import seed_requirements
from app.services.reviews import seed_reviews
from app.services.test_points import seed_test_points
from app.services.test_cases import seed_test_cases
from app.services.executions import seed_execution_data
from app.services.bugs import seed_bugs
from app.services.reports import seed_reports
import uvicorn

engine = create_engine(
    'sqlite://',
    connect_args={'check_same_thread': False},
    poolclass=StaticPool,
    future=True,
)
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
    expire_on_commit=False,
    future=True,
)

Base.metadata.create_all(bind=engine)

with SessionLocal() as db:
    seed_projects(db)
    seed_requirements(db)
    seed_reviews(db)
    seed_test_points(db)
    seed_test_cases(db)
    seed_execution_data(db)
    seed_bugs(db)
    seed_reports(db)
    db.commit()


def override_get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
uvicorn.run(app, host='127.0.0.1', port=8000)
