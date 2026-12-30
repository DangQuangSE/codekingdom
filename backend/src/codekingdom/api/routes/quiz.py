from uuid import UUID

from fastapi import APIRouter

from codekingdom.api.deps import CurrentUserId, DbSession, Now, Rng
from codekingdom.api.schemas.answers import AnswerIn, AnswerOut, ReportIn
from codekingdom.api.schemas.common import ErrorOut
from codekingdom.api.schemas.questions import QuestionOut
from codekingdom.services.quiz import quiz, reports
from codekingdom.services.quiz.attempts import QuestionView

router = APIRouter(tags=["quiz"], responses={401: {"model": ErrorOut}, 409: {"model": ErrorOut}})


@router.post("/questions/next", response_model=QuestionOut)
def next_question(db: DbSession, now: Now, rng: Rng, user_id: CurrentUserId) -> QuestionView:
    """Còn câu chưa trả lời thì trả lại đúng câu đó."""
    return quiz.next_question(db, user_id, now, rng)


@router.post(
    "/attempts/{attempt_id}/answer",
    response_model=AnswerOut,
    responses={404: {"model": ErrorOut}},
)
def answer_question(
    attempt_id: UUID, body: AnswerIn, db: DbSession, now: Now, user_id: CurrentUserId
) -> quiz.AnswerView:
    return quiz.answer_question(db, user_id, attempt_id, body.answer, now)


@router.post("/attempts/{attempt_id}/report", status_code=204, responses={404: {"model": ErrorOut}})
def report_question(
    attempt_id: UUID, body: ReportIn, db: DbSession, now: Now, user_id: CurrentUserId
) -> None:
    """Báo lỗi câu hỏi của lượt này, trước hay sau khi trả lời đều được."""
    reports.report_question(db, user_id, attempt_id, body.reason, now)
