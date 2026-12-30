from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from codekingdom.core.quiz.questions import AttemptContext, QuestionKind
from codekingdom.core.quiz.rewards import Difficulty
from codekingdom.core.skills.skills import Skill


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
