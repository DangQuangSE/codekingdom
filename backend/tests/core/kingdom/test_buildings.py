import pytest

from codekingdom.core.kingdom.buildings import (
    gold_capacity,
    is_level_capped,
    passes_challenge,
    upgrade_cost,
)
from codekingdom.core.kingdom.enums import Building


@pytest.mark.parametrize("level", range(1, 21))
@pytest.mark.parametrize("building", Building)
def test_every_upgrade_fits_in_a_treasury_of_the_same_level(building, level):
    """Nếu sai, người chơi kẹt vĩnh viễn vì Kho Báu không chứa đủ tiền nâng cấp."""
    assert upgrade_cost(building, level) <= gold_capacity(level)


def test_town_hall_caps_other_buildings_only():
    assert is_level_capped(Building.ACADEMY, 2, town_hall_level=2)
    assert not is_level_capped(Building.ACADEMY, 1, town_hall_level=2)
    assert not is_level_capped(Building.TOWN_HALL, 2, town_hall_level=2)


def test_challenge_needs_four_correct():
    assert not passes_challenge(3)
    assert passes_challenge(4)
