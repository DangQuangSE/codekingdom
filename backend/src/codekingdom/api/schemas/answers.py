from pydantic import BaseModel, ConfigDict, Field

from codekingdom.api.constants import MAX_ANSWER_LENGTH, MAX_REPORT_LENGTH, MIN_REPORT_LENGTH
from codekingdom.api.schemas.battle import BattleOut
from codekingdom.api.schemas.challenges import ChallengeOut
from codekingdom.api.schemas.reviews import ReviewResultOut


class AnswerIn(BaseModel):
    answer: str = Field(max_length=MAX_ANSWER_LENGTH)


class ReportIn(BaseModel):
    reason: str = Field(min_length=MIN_REPORT_LENGTH, max_length=MAX_REPORT_LENGTH)


class AnswerOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    is_correct: bool
    correct_answer: str
    explanation: str
    gold_earned: int
    gold_lost: int
    knowledge_earned: int
    combo: int
    challenge: ChallengeOut | None
    review: ReviewResultOut | None
    battle: BattleOut | None
