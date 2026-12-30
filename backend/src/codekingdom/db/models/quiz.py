from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import (
    ForeignKey,
    Index,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from codekingdom.db.constants import (
    CODE_LENGTH,
    DIFFICULTY_LENGTH,
    MODEL_VERSION_LENGTH,
    SKILL_LENGTH,
    TEMPLATE_KEY_LENGTH,
)
from codekingdom.db.models.base import Base


class Question(Base):
    __tablename__ = "questions"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    skill: Mapped[str] = mapped_column(String(SKILL_LENGTH), index=True)
    kind: Mapped[str] = mapped_column(String(CODE_LENGTH))
    difficulty: Mapped[str] = mapped_column(String(DIFFICULTY_LENGTH))
    difficulty_rating: Mapped[float]
    prompt: Mapped[str] = mapped_column(Text)
    code: Mapped[str | None] = mapped_column(Text)
    # NULL nghĩa là câu tự gõ đáp án
    options: Mapped[list[str] | None] = mapped_column(JSONB(none_as_null=True))
    correct_answer: Mapped[str] = mapped_column(Text)
    explanation: Mapped[str] = mapped_column(Text)
    template_key: Mapped[str | None] = mapped_column(String(TEMPLATE_KEY_LENGTH))
    source: Mapped[str | None] = mapped_column(Text)
    is_active: Mapped[bool] = mapped_column(default=True)


class Review(Base):
    __tablename__ = "reviews"
    __table_args__ = (
        UniqueConstraint("user_id", "question_id", name="uq_reviews_user_question"),
        Index("ix_reviews_user_id_due_at", "user_id", "due_at"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    question_id: Mapped[UUID] = mapped_column(ForeignKey("questions.id"), index=True)
    # Số lần ôn đúng liên tiếp
    passed: Mapped[int] = mapped_column(default=0)
    # NULL nghĩa là đã vá xong
    due_at: Mapped[datetime | None]


class Attempt(Base):
    __tablename__ = "attempts"
    __table_args__ = (Index("ix_attempts_user_id_asked_at", "user_id", "asked_at"),)

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    question_id: Mapped[UUID] = mapped_column(ForeignKey("questions.id"), index=True)
    challenge_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("challenges.id", ondelete="CASCADE"), index=True
    )
    battle_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("battles.id", ondelete="CASCADE"), index=True
    )
    review_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("reviews.id", ondelete="CASCADE"), index=True
    )
    asked_at: Mapped[datetime]
    answered_at: Mapped[datetime | None]
    answer: Mapped[str | None] = mapped_column(Text)
    is_correct: Mapped[bool | None]

    # Phục vụ đánh giá model. Phải ghi từ lượt đầu tiên vì về sau không khôi phục được.
    context: Mapped[str] = mapped_column(String(CODE_LENGTH))
    is_random: Mapped[bool]
    predicted_p: Mapped[float | None]
    model_version: Mapped[str | None] = mapped_column(String(MODEL_VERSION_LENGTH))


class QuestionReport(Base):
    __tablename__ = "question_reports"

    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    question_id: Mapped[UUID] = mapped_column(
        ForeignKey("questions.id"), primary_key=True, index=True
    )
    reason: Mapped[str] = mapped_column(Text)
    reported_at: Mapped[datetime]
