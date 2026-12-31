import re
from dataclasses import dataclass, field

from codekingdom.core.accounts.constants import (
    MAX_PASSWORD_LENGTH,
    MIN_PASSWORD_LENGTH,
    USERNAME_PATTERN,
)


@dataclass(frozen=True)
class Credentials:
    username: str
    # Không để mật khẩu lọt vào log khi in cả đối tượng.
    password: str = field(repr=False)


def normalize_username(username: str) -> str:
    return username.strip().lower()


def is_valid_username(username: str) -> bool:
    return re.fullmatch(USERNAME_PATTERN, username) is not None


def is_valid_password(password: str) -> bool:
    return MIN_PASSWORD_LENGTH <= len(password) <= MAX_PASSWORD_LENGTH
