import hashlib
import secrets
from datetime import datetime, timedelta
from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from codekingdom.db.models import Kingdom, LoginSession, User

SESSION_LIFETIME = timedelta(days=30)


def start_guest(db: Session, now: datetime) -> str:
    """Tạo người chơi thử cùng thành trì mới, trả về token để đặt vào cookie."""
    user_id = uuid4()
    token = secrets.token_urlsafe(32)
    db.add(User(id=user_id, created_at=now))
    db.flush()
    db.add(Kingdom(user_id=user_id, gold_settled_at=now))
    db.add(
        LoginSession(token_hash=_hash(token), user_id=user_id, expires_at=now + SESSION_LIFETIME)
    )
    db.commit()
    return token


def find_user_id(db: Session, token: str, now: datetime) -> UUID | None:
    return db.scalar(
        select(LoginSession.user_id).where(
            LoginSession.token_hash == _hash(token), LoginSession.expires_at > now
        )
    )


def _hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()
