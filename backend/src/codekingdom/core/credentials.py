"""Quy định về tên đăng nhập, mật khẩu và số lần thử sai."""

import re
from dataclasses import dataclass, field
from datetime import timedelta

USERNAME_PATTERN = re.compile(r"[a-z0-9_]{3,20}")
MIN_PASSWORD_LENGTH = 8
MAX_PASSWORD_LENGTH = 128

MAX_FAILED_LOGINS = 5
LOGIN_BLOCK = timedelta(minutes=15)


@dataclass(frozen=True)
class Credentials:
    username: str
    # Không để mật khẩu lọt vào log khi in cả đối tượng.
    password: str = field(repr=False)


def normalize_username(username: str) -> str:
    """Không phân biệt hoa thường, để không có hai tài khoản `An` và `an`."""
    return username.strip().lower()


def is_valid_username(username: str) -> bool:
    return USERNAME_PATTERN.fullmatch(username) is not None


def is_valid_password(password: str) -> bool:
    return MIN_PASSWORD_LENGTH <= len(password) <= MAX_PASSWORD_LENGTH
