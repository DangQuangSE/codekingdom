import hashlib
import secrets
from datetime import datetime, timedelta
from functools import lru_cache
from uuid import UUID, uuid4

from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from codekingdom.core.accounts.credentials import (
    LOGIN_BLOCK,
    MAX_FAILED_LOGINS,
    Credentials,
    is_valid_password,
    is_valid_username,
    normalize_username,
)
from codekingdom.core.skills.skills import STARTER_SKILLS
from codekingdom.db.models import Kingdom, LoginSession, User, UserSkill
from codekingdom.services.accounts.passwords import hash_password, is_password_correct
from codekingdom.services.errors import GameError

SESSION_LIFETIME = timedelta(days=30)


def start_guest(db: Session, now: datetime) -> str:
    """Tạo người chơi thử cùng thành trì mới, trả về token để đặt vào cookie."""
    user = _add_user(db, now)
    token = _open_session(db, user.id, now)
    db.commit()
    return token


def register(db: Session, credentials: Credentials, guest_token: str | None, now: datetime) -> str:
    """Đang chơi thử thì gắn tên vào chính người chơi đó, nên tiến độ được giữ nguyên."""
    username = normalize_username(credentials.username)
    if not is_valid_username(username):
        raise GameError(
            "INVALID_USERNAME",
            "Tên đăng nhập cần 3 đến 20 ký tự, chỉ gồm chữ không dấu, số và dấu gạch dưới.",
        )
    if not is_valid_password(credentials.password):
        raise GameError("INVALID_PASSWORD", "Mật khẩu cần từ 8 đến 128 ký tự.")
    password_hash = hash_password(credentials.password)

    user = _lock_guest(db, guest_token, now) or _add_user(db, now)
    user.username = username
    user.password_hash = password_hash
    try:
        db.flush()
    except IntegrityError as error:
        raise GameError("USERNAME_TAKEN", "Tên đăng nhập này đã có người dùng.") from error
    token = _replace_session(db, guest_token, user.id, now)
    db.commit()
    return token


def log_in(db: Session, credentials: Credentials, old_token: str | None, now: datetime) -> str:
    # Khóa dòng để nhiều request đoán mật khẩu cùng lúc vẫn bị đếm đủ.
    user = db.scalar(
        select(User)
        .where(User.username == normalize_username(credentials.username))
        .with_for_update()
    )
    if user and user.login_blocked_until and user.login_blocked_until > now:
        raise GameError("LOGIN_BLOCKED", "Bạn đã nhập sai nhiều lần. Hãy thử lại sau 15 phút.")

    # Tên không tồn tại vẫn phải băm, nếu không thời gian trả lời sẽ để lộ tên nào có thật.
    password_hash = (user and user.password_hash) or _unknown_user_hash()
    is_correct = is_password_correct(credentials.password, password_hash)
    if user is None or not is_correct:
        if user:
            _record_failed_login(user, now)
            db.commit()
        raise GameError("WRONG_CREDENTIALS", "Tên đăng nhập hoặc mật khẩu không đúng.")

    user.failed_logins = 0
    user.login_blocked_until = None
    token = _replace_session(db, old_token, user.id, now)
    db.commit()
    return token


def log_out(db: Session, token: str) -> None:
    _close_session(db, token)
    db.commit()


def find_user_id(db: Session, token: str, now: datetime) -> UUID | None:
    return db.scalar(
        select(LoginSession.user_id).where(
            LoginSession.token_hash == _hash(token), LoginSession.expires_at > now
        )
    )


def find_username(db: Session, user_id: UUID) -> str | None:
    """None nghĩa là đang chơi thử."""
    return db.get_one(User, user_id).username


def _add_user(db: Session, now: datetime) -> User:
    user = User(id=uuid4(), created_at=now)
    db.add(user)
    db.flush()
    db.add(Kingdom(user_id=user.id, gold_settled_at=now))
    db.add_all(UserSkill(user_id=user.id, skill=skill, unlocked_at=now) for skill in STARTER_SKILLS)
    return user


def _lock_guest(db: Session, token: str | None, now: datetime) -> User | None:
    user_id = find_user_id(db, token, now) if token else None
    if user_id is None:
        return None
    user = db.get_one(User, user_id, with_for_update=True, populate_existing=True)
    if user.username is not None:
        raise GameError("ALREADY_REGISTERED", "Bạn đã có tài khoản. Hãy đăng xuất trước.")
    return user


def _record_failed_login(user: User, now: datetime) -> None:
    user.failed_logins += 1
    if user.failed_logins >= MAX_FAILED_LOGINS:
        user.failed_logins = 0
        user.login_blocked_until = now + LOGIN_BLOCK


def _replace_session(db: Session, old_token: str | None, user_id: UUID, now: datetime) -> str:
    """Luôn cấp token mới khi đổi quyền, để token cũ bị lộ không dùng được nữa."""
    if old_token:
        _close_session(db, old_token)
    return _open_session(db, user_id, now)


def _open_session(db: Session, user_id: UUID, now: datetime) -> str:
    token = secrets.token_urlsafe(32)
    db.add(
        LoginSession(token_hash=_hash(token), user_id=user_id, expires_at=now + SESSION_LIFETIME)
    )
    return token


def _close_session(db: Session, token: str) -> None:
    db.execute(delete(LoginSession).where(LoginSession.token_hash == _hash(token)))


@lru_cache
def _unknown_user_hash() -> str:
    return hash_password(secrets.token_urlsafe())


def _hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()
