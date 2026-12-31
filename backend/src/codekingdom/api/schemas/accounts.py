from pydantic import BaseModel, Field

from codekingdom.api.constants import MAX_CREDENTIAL_INPUT


class CredentialsIn(BaseModel):
    username: str = Field(max_length=MAX_CREDENTIAL_INPUT)
    password: str = Field(max_length=MAX_CREDENTIAL_INPUT)


class SessionOut(BaseModel):
    username: str | None
