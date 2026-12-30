import random
from datetime import UTC, datetime
from typing import Annotated
from uuid import UUID

from fastapi import Cookie, Depends
from sqlalchemy.orm import Session

from codekingdom.api.errors import ApiError
from codekingdom.db.session import get_session
from codekingdom.services.accounts import accounts

SESSION_COOKIE = "ck_session"


def get_now() -> datetime:
    return datetime.now(UTC)


def get_rng() -> random.Random:
    return random.Random()


DbSession = Annotated[Session, Depends(get_session)]
Now = Annotated[datetime, Depends(get_now)]
Rng = Annotated[random.Random, Depends(get_rng)]
SessionToken = Annotated[str | None, Cookie(alias=SESSION_COOKIE, include_in_schema=False)]


def find_current_user_id(db: DbSession, now: Now, token: SessionToken = None) -> UUID | None:
    return accounts.find_user_id(db, token, now) if token else None


OptionalUserId = Annotated[UUID | None, Depends(find_current_user_id)]


def require_user_id(user_id: OptionalUserId) -> UUID:
    if user_id is None:
        raise ApiError(401, "NOT_SIGNED_IN", "Hãy bắt đầu chơi hoặc đăng nhập.")
    return user_id


CurrentUserId = Annotated[UUID, Depends(require_user_id)]
