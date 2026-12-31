from codekingdom.core.kingdom.constants import (
    CHALLENGE_PASS,
    FIRST_LEVEL_COST,
    FIRST_TREASURY_CAPACITY,
    GOLD_RATE_PER_ACADEMY_LEVEL,
)
from codekingdom.core.kingdom.enums import Building


def upgrade_cost(building: Building, level: int) -> int:
    return FIRST_LEVEL_COST[building] * _doubled(level)


def gold_rate_per_hour(academy_level: int) -> int:
    return GOLD_RATE_PER_ACADEMY_LEVEL * academy_level


def gold_capacity(treasury_level: int) -> int:
    return FIRST_TREASURY_CAPACITY * _doubled(treasury_level)


def is_level_capped(building: Building, level: int, town_hall_level: int) -> bool:
    return building is not Building.TOWN_HALL and level >= town_hall_level


def passes_challenge(correct_answers: int) -> bool:
    return correct_answers >= CHALLENGE_PASS


def _doubled(level: int) -> int:
    return 1 << (level - 1)
