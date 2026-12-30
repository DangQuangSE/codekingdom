from fastapi import APIRouter

from codekingdom.api.deps import CurrentUserId, DbSession, Now, Rng
from codekingdom.api.schemas.challenges import ChallengeTurnOut
from codekingdom.api.schemas.common import ErrorOut
from codekingdom.api.schemas.kingdom import KingdomOut, UpgradeIn
from codekingdom.core.kingdom.buildings import Building
from codekingdom.services.kingdom import challenges, kingdoms

router = APIRouter(tags=["kingdom"], responses={401: {"model": ErrorOut}})


@router.get("/kingdom", response_model=KingdomOut)
def get_kingdom(db: DbSession, now: Now, user_id: CurrentUserId) -> kingdoms.KingdomView:
    return kingdoms.view_kingdom(db, user_id, now)


@router.post(
    "/buildings/{name}/upgrade", response_model=KingdomOut, responses={409: {"model": ErrorOut}}
)
def upgrade_building(
    name: Building, body: UpgradeIn, db: DbSession, now: Now, user_id: CurrentUserId
) -> kingdoms.KingdomView:
    return kingdoms.upgrade_building(db, user_id, name, body.from_level, now)


@router.post("/challenges", response_model=ChallengeTurnOut, responses={409: {"model": ErrorOut}})
def take_challenge_turn(
    body: UpgradeIn, db: DbSession, now: Now, rng: Rng, user_id: CurrentUserId
) -> challenges.ChallengeTurn:
    """Mở thử thách nâng Tòa Thị Chính, hoặc lấy câu tiếp theo của thử thách đang dở."""
    return challenges.take_turn(db, user_id, body.from_level, now, rng)
