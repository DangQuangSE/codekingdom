from pydantic import BaseModel, Field


class CredentialsIn(BaseModel):
    """Chỉ chặn chuỗi quá dài. Quy định về tên và mật khẩu nằm ở `core/credentials.py`."""

    username: str = Field(max_length=200)
    password: str = Field(max_length=200)


class SessionOut(BaseModel):
    username: str | None = Field(description="null nghĩa là đang chơi thử")
