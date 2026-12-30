from datetime import timedelta

from codekingdom.core.accounts.constants import (
    LOGIN_BLOCK,
    MAX_PASSWORD_LENGTH,
    MAX_USERNAME_LENGTH,
    MIN_PASSWORD_LENGTH,
    MIN_USERNAME_LENGTH,
)
from codekingdom.services.errors import ErrorMessage

SESSION_LIFETIME = timedelta(days=30)
TOKEN_BYTES = 32

# Mức OWASP đề xuất cho Argon2id, mỗi lần băm dùng 19 MB.
ARGON2_TIME_COST = 2
ARGON2_MEMORY_KIB = 19_456
ARGON2_PARALLELISM = 1

INVALID_USERNAME = ErrorMessage(
    "INVALID_USERNAME",
    f"Tên đăng nhập cần {MIN_USERNAME_LENGTH} đến {MAX_USERNAME_LENGTH} ký tự, "
    "chỉ gồm chữ không dấu, số và dấu gạch dưới.",
)
INVALID_PASSWORD = ErrorMessage(
    "INVALID_PASSWORD",
    f"Mật khẩu cần từ {MIN_PASSWORD_LENGTH} đến {MAX_PASSWORD_LENGTH} ký tự.",
)
USERNAME_TAKEN = ErrorMessage("USERNAME_TAKEN", "Tên đăng nhập này đã có người dùng.")
ALREADY_REGISTERED = ErrorMessage("ALREADY_REGISTERED", "Bạn đã có tài khoản. Hãy đăng xuất trước.")
WRONG_CREDENTIALS = ErrorMessage("WRONG_CREDENTIALS", "Tên đăng nhập hoặc mật khẩu không đúng.")
LOGIN_BLOCKED = ErrorMessage(
    "LOGIN_BLOCKED",
    f"Bạn đã nhập sai nhiều lần. Hãy thử lại sau {int(LOGIN_BLOCK.total_seconds() // 60)} phút.",
)
