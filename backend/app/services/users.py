from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import AppError
from app.db.models.user import User


DEFAULT_USERS = (
    {
        "username": "owner",
        "display_name": "Default Owner",
        "email": "owner@example.com",
    },
    {
        "username": "reviewer",
        "display_name": "Default Reviewer",
        "email": "reviewer@example.com",
    },
)


def _build_user_summary(user: User) -> dict:
    return {
        "user_id": user.id,
        "username": user.username,
        "display_name": user.display_name,
        "email": user.email,
        "status": user.status,
    }


def seed_users(db: Session) -> None:
    usernames = [item["username"] for item in DEFAULT_USERS]
    existing_users = db.scalars(select(User).where(User.username.in_(usernames))).all()
    existing_by_username = {item.username: item for item in existing_users}

    created = False
    for item in DEFAULT_USERS:
        if item["username"] in existing_by_username:
            continue
        db.add(
            User(
                username=item["username"],
                display_name=item["display_name"],
                email=item["email"],
            )
        )
        created = True

    if created:
        try:
            db.commit()
        except IntegrityError:
            db.rollback()


def list_users(db: Session) -> list[dict]:
    seed_users(db)
    users = db.scalars(
        select(User).where(User.is_deleted.is_(False)).order_by(User.id)
    ).all()
    return [_build_user_summary(item) for item in users]


def create_user(db: Session, payload: dict) -> dict:
    seed_users(db)
    username = payload["username"].strip()
    display_name = payload["display_name"].strip()
    email = payload.get("email")
    normalized_email = email.strip() if isinstance(email, str) and email.strip() else None

    exists = db.scalar(select(User.id).where(User.username == username))
    if exists:
        raise AppError("username already exists", status_code=409)

    user = User(
        username=username,
        display_name=display_name,
        email=normalized_email,
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise AppError("username already exists", status_code=409) from None
    db.refresh(user)
    return _build_user_summary(user)


def require_user(db: Session, user_id: int | None, error_message: str = "user not found") -> None:
    if user_id is None:
        return
    user = db.scalar(select(User.id).where(User.id == user_id, User.is_deleted.is_(False)))
    if not user:
        raise AppError(error_message, status_code=404)


def require_users(db: Session, user_ids: list[int], error_message: str = "user not found") -> None:
    if not user_ids:
        return
    existing_user_ids = set(
        db.scalars(select(User.id).where(User.id.in_(user_ids), User.is_deleted.is_(False))).all()
    )
    for user_id in user_ids:
        if user_id not in existing_user_ids:
            raise AppError(error_message, status_code=404)
