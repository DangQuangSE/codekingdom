from uuid import UUID

from pydantic import BaseModel, ConfigDict

from codekingdom.core.quiz.enums import AttemptContext, Difficulty, QuestionKind
from codekingdom.core.skills.enums import Skill


class QuestionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    attempt_id: UUID
    context: AttemptContext
    skill: Skill
    kind: QuestionKind
    difficulty: Difficulty
    prompt: str
    code: str | None
    options: list[str] | None
