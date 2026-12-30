from uuid import UUID

from fastapi import APIRouter

from codekingdom.api.deps import CurrentUserId, DbSession, Now, Rng
from codekingdom.api.schemas.battle import BattleOut
from codekingdom.api.schemas.common import ErrorOut
from codekingdom.api.schemas.questions import QuestionOut
from codekingdom.services.battle import battles
from codekingdom.services.quiz.attempts import QuestionView

router = APIRouter(tags=["battle"], responses={401: {"model": ErrorOut}})


@router.post("/battles", response_model=BattleOut)
def start_battle(db: DbSession, now: Now, user_id: CurrentUserId) -> battles.BattleView:
    return battles.start_battle(db, user_id, now)


@router.get("/battles/{battle_id}", response_model=BattleOut, responses={404: {"model": ErrorOut}})
def get_battle(
    battle_id: UUID, db: DbSession, now: Now, user_id: CurrentUserId
) -> battles.BattleView:
    return battles.view_battle(db, user_id, battle_id, now)


@router.post(
    "/battles/{battle_id}/questions/next",
    response_model=QuestionOut,
    responses={404: {"model": ErrorOut}, 409: {"model": ErrorOut}},
)
def next_battle_question(
    battle_id: UUID, db: DbSession, now: Now, rng: Rng, user_id: CurrentUserId
) -> QuestionView:
    return battles.next_question(db, user_id, battle_id, now, rng)
