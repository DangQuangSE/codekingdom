from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from codekingdom.services.errors import GameError

# Lỗi luật game không có trong bảng này thì trả 409.
STATUS_BY_CODE = {
    "INVALID_USERNAME": 400,
    "INVALID_PASSWORD": 400,
    "WRONG_CREDENTIALS": 403,
    "LOGIN_BLOCKED": 429,
    "ATTEMPT_NOT_FOUND": 404,
}


class ApiError(Exception):
    def __init__(self, status: int, code: str, message: str) -> None:
        super().__init__(message)
        self.status = status
        self.code = code
        self.message = message


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(ApiError)
    def handle_api_error(_: Request, error: ApiError) -> JSONResponse:
        return _response(error.status, error.code, error.message)

    @app.exception_handler(GameError)
    def handle_game_error(_: Request, error: GameError) -> JSONResponse:
        return _response(STATUS_BY_CODE.get(error.code, 409), error.code, error.message)


def _response(status: int, code: str, message: str) -> JSONResponse:
    return JSONResponse(status_code=status, content={"code": code, "message": message})
