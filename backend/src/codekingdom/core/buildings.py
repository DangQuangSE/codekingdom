"""Các con số ở đây là giá trị khởi điểm, chỉnh lại sau khi chơi thử."""

from enum import StrEnum


class Building(StrEnum):
    TOWN_HALL = "town_hall"
    ACADEMY = "academy"
    TREASURY = "treasury"


FIRST_LEVEL_COST = {Building.TOWN_HALL: 150, Building.ACADEMY: 80, Building.TREASURY: 100}

CHALLENGE_QUESTIONS = 5
CHALLENGE_PASS = 4


def upgrade_cost(building: Building, level: int) -> int:
    """Giá để nâng từ `level` lên `level + 1`."""
    return FIRST_LEVEL_COST[building] * 2 ** (level - 1)


def gold_rate_per_hour(academy_level: int) -> int:
    return 60 * academy_level


def gold_capacity(treasury_level: int) -> int:
    return 200 * 2 ** (treasury_level - 1)


def is_level_capped(building: Building, level: int, town_hall_level: int) -> bool:
    """Tòa Thị Chính giới hạn cấp của mọi công trình khác."""
    return building is not Building.TOWN_HALL and level >= town_hall_level


def passes_challenge(correct_answers: int) -> bool:
    return correct_answers >= CHALLENGE_PASS
