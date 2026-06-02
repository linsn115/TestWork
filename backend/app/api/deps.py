from collections.abc import Generator

from app.core.config import Settings, get_settings
from app.db.session import get_session_factory


def get_db() -> Generator:
    db = get_session_factory()()
    try:
        yield db
    finally:
        db.close()


def get_app_settings() -> Settings:
    return get_settings()
