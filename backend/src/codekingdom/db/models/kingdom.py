from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Index,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from codekingdom.db.models.base import Base


class Kingdom(Base):
    __tablename__ = "kingdoms"
    __table_args__ = (
        CheckConstraint("gold >= 0", name="gold_not_negative"),
        CheckConstraint(
            "town_hall_level >= 1 AND academy_level >= 1 AND treasury_level >= 1",
            name="levels_start_at_one",
        ),
    )

    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    gold: Mapped[int] = mapped_column(default=0)
    gold_settled_at: Mapped[datetime]
    knowledge_points: Mapped[int] = mapped_column(default=0)
    combo: Mapped[int] = mapped_column(default=0)
    town_hall_level: Mapped[int] = mapped_column(default=1)
    academy_level: Mapped[int] = mapped_column(default=1)
    treasury_level: Mapped[int] = mapped_column(default=1)


class Challenge(Base):
    """Một lần thử nâng Tòa Thị Chính. Mỗi người chỉ có một lần đang dở."""

    __tablename__ = "challenges"
    __table_args__ = (
        Index(
            "uq_challenges_open_per_user",
            "user_id",
            unique=True,
            postgresql_where=text("finished_at IS NULL"),
        ),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    from_level: Mapped[int]
    started_at: Mapped[datetime]
    finished_at: Mapped[datetime | None]
    is_passed: Mapped[bool | None]
