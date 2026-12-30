from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from codekingdom.core.kingdom.buildings import (
    Building,
    gold_capacity,
    gold_rate_per_hour,
    is_level_capped,
    upgrade_cost,
)
from codekingdom.core.kingdom.gold import GoldState, settle
from codekingdom.db.models import Challenge, Kingdom
from codekingdom.services.errors import GameError


@dataclass(frozen=True)
class BuildingView:
    name: Building
    level: int
    upgrade_cost: int
    level_capped: bool


@dataclass(frozen=True)
class KingdomView:
    gold: int
    gold_rate_per_hour: int
    gold_capacity: int
    knowledge_points: int
    combo: int
    has_open_challenge: bool
    buildings: list[BuildingView]


def view_kingdom(db: Session, user_id: UUID, now: datetime) -> KingdomView:
    has_open_challenge = find_open_challenge(db, user_id) is not None
    return _to_view(db.get_one(Kingdom, user_id), now, has_open_challenge)


def upgrade_building(
    db: Session, user_id: UUID, building: Building, from_level: int, now: datetime
) -> KingdomView:
    """`from_level` là cấp người chơi đang thấy, để bấm đúp không nâng hai cấp."""
    kingdom = lock_kingdom(db, user_id)
    level = _level(kingdom, building)

    require_same_level(level, from_level)
    if building is Building.TOWN_HALL:
        raise GameError("CHALLENGE_REQUIRED", "Cần vượt qua chuỗi câu hỏi để nâng Tòa Thị Chính.")
    if is_level_capped(building, level, kingdom.town_hall_level):
        raise GameError("LEVEL_CAPPED", "Hãy nâng cấp Tòa Thị Chính trước.")
    if find_open_challenge(db, user_id):
        raise GameError("CHALLENGE_OPEN", "Hãy hoàn thành thử thách Tòa Thị Chính trước.")
    require_gold(kingdom, upgrade_cost(building, level), now)

    pay_and_level_up(kingdom, building, now)
    view = _to_view(kingdom, now, has_open_challenge=False)
    db.commit()
    return view


def find_open_challenge(db: Session, user_id: UUID) -> Challenge | None:
    return db.scalar(
        select(Challenge).where(Challenge.user_id == user_id, Challenge.finished_at.is_(None))
    )


def require_same_level(level: int, from_level: int) -> None:
    if level != from_level:
        raise GameError("LEVEL_CHANGED", "Công trình đã đổi cấp, hãy xem lại rồi thử lại.")


def require_gold(kingdom: Kingdom, cost: int, now: datetime) -> None:
    if settled_gold(kingdom, now).gold < cost:
        raise GameError("NOT_ENOUGH_GOLD", "Không đủ vàng để nâng cấp.")


def pay_and_level_up(kingdom: Kingdom, building: Building, now: datetime) -> None:
    level = _level(kingdom, building)
    # Chốt vàng theo tốc độ và sức chứa cũ trước khi đổi cấp.
    settled = settled_gold(kingdom, now)
    cost = upgrade_cost(building, level)
    save_gold(kingdom, GoldState(settled.gold - cost, settled.settled_at))
    setattr(kingdom, f"{building.value}_level", level + 1)


def lock_kingdom(db: Session, user_id: UUID) -> Kingdom:
    return db.get_one(Kingdom, user_id, with_for_update=True, populate_existing=True)


def save_gold(kingdom: Kingdom, state: GoldState) -> None:
    kingdom.gold = state.gold
    kingdom.gold_settled_at = state.settled_at


def _level(kingdom: Kingdom, building: Building) -> int:
    level: int = getattr(kingdom, f"{building.value}_level")
    return level


def settled_gold(kingdom: Kingdom, now: datetime) -> GoldState:
    return settle(
        GoldState(kingdom.gold, kingdom.gold_settled_at),
        gold_rate_per_hour(kingdom.academy_level),
        gold_capacity(kingdom.treasury_level),
        now,
    )


def _to_view(kingdom: Kingdom, now: datetime, has_open_challenge: bool) -> KingdomView:
    return KingdomView(
        gold=settled_gold(kingdom, now).gold,
        gold_rate_per_hour=gold_rate_per_hour(kingdom.academy_level),
        gold_capacity=gold_capacity(kingdom.treasury_level),
        knowledge_points=kingdom.knowledge_points,
        combo=kingdom.combo,
        has_open_challenge=has_open_challenge,
        buildings=[
            BuildingView(
                name=building,
                level=_level(kingdom, building),
                upgrade_cost=upgrade_cost(building, _level(kingdom, building)),
                level_capped=is_level_capped(
                    building, _level(kingdom, building), kingdom.town_hall_level
                ),
            )
            for building in Building
        ],
    )
