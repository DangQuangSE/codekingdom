from fastapi import APIRouter, Response

from codekingdom.api.deps import (
    SESSION_COOKIE,
    CurrentUserId,
    DbSession,
    Now,
    OptionalUserId,
    SessionToken,
)
from codekingdom.api.schemas.accounts import CredentialsIn, SessionOut
from codekingdom.api.schemas.common import ErrorOut
from codekingdom.core.accounts.credentials import Credentials
from codekingdom.services.accounts import accounts
from codekingdom.settings import get_settings

router = APIRouter(tags=["session"])


@router.get("/session", response_model=SessionOut, responses={401: {"model": ErrorOut}})
def get_current_session(db: DbSession, user_id: CurrentUserId) -> SessionOut:
    return SessionOut(username=accounts.find_username(db, user_id))


@router.post("/session/guest", status_code=204)
def start_guest_session(
    response: Response, db: DbSession, now: Now, user_id: OptionalUserId
) -> None:
    """Bắt đầu chơi thử. Đang có phiên thì giữ nguyên, để không mất tiến độ."""
    if user_id is None:
        _set_session_cookie(response, accounts.start_guest(db, now))


@router.post(
    "/session/register",
    status_code=204,
    responses={400: {"model": ErrorOut}, 409: {"model": ErrorOut}},
)
def register(
    body: CredentialsIn, response: Response, db: DbSession, now: Now, token: SessionToken = None
) -> None:
    credentials = Credentials(body.username, body.password)
    _set_session_cookie(response, accounts.register(db, credentials, token, now))


@router.post(
    "/session/login",
    status_code=204,
    responses={403: {"model": ErrorOut}, 429: {"model": ErrorOut}},
)
def log_in(
    body: CredentialsIn, response: Response, db: DbSession, now: Now, token: SessionToken = None
) -> None:
    credentials = Credentials(body.username, body.password)
    _set_session_cookie(response, accounts.log_in(db, credentials, token, now))


@router.post("/session/logout", status_code=204)
def log_out(response: Response, db: DbSession, token: SessionToken = None) -> None:
    if token:
        accounts.log_out(db, token)
    response.delete_cookie(
        SESSION_COOKIE, httponly=True, samesite="lax", secure=get_settings().cookie_secure
    )


def _set_session_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        SESSION_COOKIE,
        token,
        max_age=int(accounts.SESSION_LIFETIME.total_seconds()),
        httponly=True,
        samesite="lax",
        secure=get_settings().cookie_secure,
    )
