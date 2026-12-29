"""Hợp đồng API đã chốt để frontend làm trước. Phần xử lý viết ở tuần 2."""

from uuid import UUID

from fastapi import APIRouter

from codekingdom.api.deps import CurrentUserId
from codekingdom.api.errors import ApiError
from codekingdom.api.schemas import AnswerIn, AnswerOut, ErrorOut, QuestionOut

router = APIRouter(tags=["quiz"], responses={401: {"model": ErrorOut}, 501: {"model": ErrorOut}})


@router.post("/questions/next", response_model=QuestionOut)
def next_question(user_id: CurrentUserId) -> None:
    raise _not_built()


@router.post(
    "/attempts/{attempt_id}/answer",
    response_model=AnswerOut,
    responses={404: {"model": ErrorOut}, 409: {"model": ErrorOut}},
)
def answer_question(attempt_id: UUID, body: AnswerIn, user_id: CurrentUserId) -> None:
    raise _not_built()


def _not_built() -> ApiError:
    return ApiError(501, "NOT_BUILT", "Học Viện đang được xây.")
