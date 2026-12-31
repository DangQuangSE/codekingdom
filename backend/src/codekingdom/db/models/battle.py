from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import CheckConstraint, ForeignKey, Index, text
from sqlalchemy.orm import Mapped, mapped_column

from codekingdom.db.models.base import Base


class Battle(Base):
    __tablename__ = "battles"
    __table_args__ = (
        CheckConstraint("boss_health >= 0", name="boss_health_not_negative"),
        Index(
            "uq_battles_open_per_user",
            "user_id",
            unique=True,
            postgresql_where=text("finished_at IS NULL"),
        ),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    # Máu của thành trì tính từ mốc này, nên không cần lưu và không cần bộ đếm.
    started_at: Mapped[datetime]
    boss_health: Mapped[int]
    finished_at: Mapped[datetime | None]
    is_won: Mapped[bool | None]
