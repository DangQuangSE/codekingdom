from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

# Mức OWASP đề xuất cho Argon2id. Mỗi lần băm dùng 19 MB, vừa với máy chủ nhỏ.
_hasher = PasswordHasher(time_cost=2, memory_cost=19_456, parallelism=1)


def hash_password(password: str) -> str:
    return _hasher.hash(password)


def is_password_correct(password: str, password_hash: str) -> bool:
    try:
        return _hasher.verify(password_hash, password)
    except VerifyMismatchError:
        return False
