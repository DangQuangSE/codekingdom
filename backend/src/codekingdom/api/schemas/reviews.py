from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from codekingdom.core.quiz.enums import Difficulty, ReviewStatus
from codekingdom.core.skills.enums import Skill


class ReviewResultOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    status: ReviewStatus
    due_at: datetime | None


class ReviewOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    skill: Skill
    difficulty: Difficulty
    prompt: str
    code: str | None
    passed: int
    due_at: datetime
    is_due: bool


class NotebookOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    due_count: int
    open_count: int
    reviews_to_patch: int
    reviews: list[ReviewOut]
