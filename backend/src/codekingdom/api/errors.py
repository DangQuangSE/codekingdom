from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from codekingdom.api.constants import DEFAULT_ERROR_STATUS, STATUS_BY_CODE
from codekingdom.services.errors import GameError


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
        return _response(
            STATUS_BY_CODE.get(error.code, DEFAULT_ERROR_STATUS), error.code, error.message
        )


def _response(status: int, code: str, message: str) -> JSONResponse:
    return JSONResponse(status_code=status, content={"code": code, "message": message})
