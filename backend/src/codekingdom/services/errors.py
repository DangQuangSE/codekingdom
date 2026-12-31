from typing import NamedTuple


class ErrorMessage(NamedTuple):
    code: str
    message: str


class GameError(Exception):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
