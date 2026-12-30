from pydantic import BaseModel, ConfigDict

from codekingdom.api.schemas.questions import QuestionOut
from codekingdom.services.kingdom.challenges import ChallengeStatus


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
