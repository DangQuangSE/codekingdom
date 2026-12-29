from fastapi import APIRouter

from codekingdom.api.deps import CurrentUserId, DbSession, Now
from codekingdom.api.schemas import ErrorOut, KingdomOut, UpgradeIn
from codekingdom.core.buildings import Building
from codekingdom.services import kingdoms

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
