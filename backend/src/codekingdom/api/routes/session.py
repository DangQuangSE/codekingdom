from fastapi import APIRouter, Response

from codekingdom.api.deps import SESSION_COOKIE, DbSession, Now, OptionalUserId
from codekingdom.services import accounts
from codekingdom.settings import get_settings

router = APIRouter(tags=["session"])


@router.post("/session/guest", status_code=204)
def start_guest_session(
    response: Response, db: DbSession, now: Now, user_id: OptionalUserId
) -> None:
    """Bắt đầu chơi thử. Đang có phiên thì giữ nguyên, để không mất tiến độ."""
    if user_id is not None:
        return
    response.set_cookie(
        SESSION_COOKIE,
        accounts.start_guest(db, now),
        max_age=int(accounts.SESSION_LIFETIME.total_seconds()),
        httponly=True,
        samesite="lax",
        secure=get_settings().cookie_secure,
    )
