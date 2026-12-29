"""Các con số ở đây là giá trị khởi điểm, chỉnh lại sau khi chơi thử."""

from enum import StrEnum


class Building(StrEnum):
    TOWN_HALL = "town_hall"
    ACADEMY = "academy"
    TREASURY = "treasury"


FIRST_LEVEL_COST = {Building.TOWN_HALL: 150, Building.ACADEMY: 80, Building.TREASURY: 100}
GOLD_RATE_PER_ACADEMY_LEVEL = 60
FIRST_TREASURY_CAPACITY = 200

CHALLENGE_QUESTIONS = 5
CHALLENGE_PASS = 4


def upgrade_cost(building: Building, level: int) -> int:
    """Giá để nâng từ `level` lên `level + 1`."""
    return FIRST_LEVEL_COST[building] * _doubled(level)


def gold_rate_per_hour(academy_level: int) -> int:
    return GOLD_RATE_PER_ACADEMY_LEVEL * academy_level


def gold_capacity(treasury_level: int) -> int:
    return FIRST_TREASURY_CAPACITY * _doubled(treasury_level)


def is_level_capped(building: Building, level: int, town_hall_level: int) -> bool:
    """Tòa Thị Chính giới hạn cấp của mọi công trình khác."""
    return building is not Building.TOWN_HALL and level >= town_hall_level


def passes_challenge(correct_answers: int) -> bool:
    return correct_answers >= CHALLENGE_PASS


def _doubled(level: int) -> int:
    """1 ở cấp 1, rồi gấp đôi sau mỗi cấp."""
    return 1 << (level - 1)
