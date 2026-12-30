from pydantic import BaseModel, ConfigDict, Field

from codekingdom.api.schemas.challenges import ChallengeOut
from codekingdom.api.schemas.reviews import ReviewResultOut


class AnswerIn(BaseModel):
    answer: str = Field(max_length=2000)


class ReportIn(BaseModel):
    reason: str = Field(min_length=5, max_length=1000)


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
