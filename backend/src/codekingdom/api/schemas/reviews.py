from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from codekingdom.core.quiz.rewards import Difficulty
from codekingdom.core.skills.skills import Skill
from codekingdom.services.quiz.reviews import ReviewStatus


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
