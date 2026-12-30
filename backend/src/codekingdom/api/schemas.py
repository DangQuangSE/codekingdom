from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from codekingdom.core.buildings import Building
from codekingdom.core.questions import AttemptContext, QuestionKind
from codekingdom.core.rewards import Difficulty
from codekingdom.core.skills import Skill, Topic
from codekingdom.oracle.strength import Strength
from codekingdom.services.challenges import ChallengeStatus
from codekingdom.services.reviews import ReviewStatus


class ErrorOut(BaseModel):
    code: str
    message: str


class CredentialsIn(BaseModel):
    """Chỉ chặn chuỗi quá dài. Quy định về tên và mật khẩu nằm ở `core/credentials.py`."""

    username: str = Field(max_length=200)
    password: str = Field(max_length=200)


class SessionOut(BaseModel):
    username: str | None = Field(description="null nghĩa là đang chơi thử")


class BuildingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    name: Building
    level: int
    upgrade_cost: int
    level_capped: bool


class KingdomOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    gold: int
    gold_rate_per_hour: int
    gold_capacity: int
    knowledge_points: int
    combo: int
    has_open_challenge: bool
    buildings: list[BuildingOut]


class UpgradeIn(BaseModel):
    from_level: int = Field(ge=1)


class SkillOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    name: Skill
    topic: Topic
    is_unlocked: bool
    strength: Strength
    rating: int | None = Field(description="null nếu chưa trả lời câu nào")
    answered_count: int


class SkillMapOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    unlock_cost: int = Field(description="Điểm Tri Thức để mở thêm một kỹ năng")
    skills: list[SkillOut]


class QuestionOut(BaseModel):
    """Không thêm đáp án hay lời giải thích vào đây: người chơi đọc được toàn bộ JSON này."""

    model_config = ConfigDict(from_attributes=True)

    attempt_id: UUID
    context: AttemptContext
    skill: Skill
    kind: QuestionKind
    difficulty: Difficulty
    prompt: str
    code: str | None
    options: list[str] | None = Field(description="null nghĩa là người chơi tự gõ đáp án")


class ChallengeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    status: ChallengeStatus
    answered: int
    correct: int
    total: int
    pass_mark: int


class ChallengeTurnOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    progress: ChallengeOut
    question: QuestionOut


class AnswerIn(BaseModel):
    answer: str = Field(max_length=2000)


class ReportIn(BaseModel):
    reason: str = Field(min_length=5, max_length=1000)


class ReviewResultOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    status: ReviewStatus
    due_at: datetime | None = Field(description="null nếu bug đã vá")


class ReviewOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    skill: Skill
    difficulty: Difficulty
    prompt: str
    code: str | None
    passed: int = Field(description="Số lần ôn đúng liên tiếp")
    due_at: datetime
    is_due: bool


class NotebookOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    due_count: int
    open_count: int
    reviews_to_patch: int
    reviews: list[ReviewOut]


class AnswerOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    is_correct: bool
    correct_answer: str
    explanation: str
    gold_earned: int
    gold_lost: int = Field(description="Phần thưởng bị mất vì Kho Báu đầy")
    knowledge_earned: int
    combo: int
    challenge: ChallengeOut | None = Field(description="null nếu câu này không thuộc thử thách")
    review: ReviewResultOut | None = Field(description="null nếu Sổ Sửa Bug không đổi")
