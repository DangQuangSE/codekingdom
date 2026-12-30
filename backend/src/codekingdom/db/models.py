from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    MetaData,
    String,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    metadata = MetaData(
        naming_convention={
            "ix": "ix_%(column_0_label)s",
            "uq": "uq_%(table_name)s_%(column_0_name)s",
            "ck": "ck_%(table_name)s_%(constraint_name)s",
            "fk": "fk_%(table_name)s_%(column_0_name)s",
            "pk": "pk_%(table_name)s",
        }
    )
    type_annotation_map = {datetime: DateTime(timezone=True)}


class User(Base):
    """Người chơi thử là user chưa có `username`. Khi đăng ký chỉ cần điền thêm thông tin."""

    __tablename__ = "users"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    username: Mapped[str | None] = mapped_column(String(40), unique=True)
    password_hash: Mapped[str | None] = mapped_column(String(255))
    failed_logins: Mapped[int] = mapped_column(default=0, server_default="0")
    login_blocked_until: Mapped[datetime | None]
    created_at: Mapped[datetime]


class LoginSession(Base):
    """Chỉ lưu mã băm của token. Token thật nằm trong cookie của trình duyệt."""

    __tablename__ = "login_sessions"

    token_hash: Mapped[str] = mapped_column(String(64), primary_key=True)
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    expires_at: Mapped[datetime]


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


class UserSkill(Base):
    """Kỹ năng người chơi đã mở. Câu hỏi chỉ lấy từ các kỹ năng này."""

    __tablename__ = "skills"

    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    skill: Mapped[str] = mapped_column(String(50), primary_key=True)
    unlocked_at: Mapped[datetime]
    # NULL nghĩa là chưa trả lời câu nào
    rating: Mapped[float | None]
    answered_count: Mapped[int] = mapped_column(default=0, server_default="0")


class Question(Base):
    __tablename__ = "questions"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    skill: Mapped[str] = mapped_column(String(50), index=True)
    kind: Mapped[str] = mapped_column(String(20))
    difficulty: Mapped[str] = mapped_column(String(10))
    difficulty_rating: Mapped[float]
    prompt: Mapped[str] = mapped_column(Text)
    code: Mapped[str | None] = mapped_column(Text)
    # NULL nghĩa là câu tự gõ đáp án
    options: Mapped[list[str] | None] = mapped_column(JSONB(none_as_null=True))
    correct_answer: Mapped[str] = mapped_column(Text)
    explanation: Mapped[str] = mapped_column(Text)
    template_key: Mapped[str | None] = mapped_column(String(80))
    source: Mapped[str | None] = mapped_column(Text)
    is_active: Mapped[bool] = mapped_column(default=True)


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


class Review(Base):
    """Một bug trong Sổ Sửa Bug: câu đã trả lời sai và ngày phải ôn lại."""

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
    """Một lượt hỏi. Tạo khi đưa câu hỏi, điền kết quả khi người chơi trả lời."""

    __tablename__ = "attempts"
    __table_args__ = (Index("ix_attempts_user_id_asked_at", "user_id", "asked_at"),)

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    question_id: Mapped[UUID] = mapped_column(ForeignKey("questions.id"), index=True)
    challenge_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("challenges.id", ondelete="CASCADE"), index=True
    )
    review_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("reviews.id", ondelete="CASCADE"), index=True
    )
    asked_at: Mapped[datetime]
    answered_at: Mapped[datetime | None]
    answer: Mapped[str | None] = mapped_column(Text)
    is_correct: Mapped[bool | None]

    # Phục vụ đánh giá model. Phải ghi từ lượt đầu tiên vì về sau không khôi phục được.
    context: Mapped[str] = mapped_column(String(20))
    is_random: Mapped[bool]
    predicted_p: Mapped[float | None]
    model_version: Mapped[str | None] = mapped_column(String(40))


class QuestionReport(Base):
    """Người chơi báo câu hỏi có vấn đề. Mỗi người một báo cáo cho mỗi câu, gửi lại thì ghi đè."""

    __tablename__ = "question_reports"

    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    question_id: Mapped[UUID] = mapped_column(
        ForeignKey("questions.id"), primary_key=True, index=True
    )
    reason: Mapped[str] = mapped_column(Text)
    reported_at: Mapped[datetime]
