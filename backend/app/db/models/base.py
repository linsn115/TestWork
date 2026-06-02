from sqlalchemy.orm import DeclarativeBase

from app.db.base import metadata


class Base(DeclarativeBase):
    metadata = metadata
