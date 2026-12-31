from datetime import datetime
from uuid import UUID

from sqlalchemy import (
    ForeignKey,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column

from codekingdom.db.constants import SKILL_LENGTH
from codekingdom.db.models.base import Base


class UserSkill(Base):
    __tablename__ = "skills"

    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    skill: Mapped[str] = mapped_column(String(SKILL_LENGTH), primary_key=True)
    unlocked_at: Mapped[datetime]
    # NULL nghĩa là chưa trả lời câu nào
    rating: Mapped[float | None]
    answered_count: Mapped[int] = mapped_column(default=0, server_default="0")
