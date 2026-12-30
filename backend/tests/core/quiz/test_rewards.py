import pytest

from codekingdom.core.quiz.enums import Difficulty
from codekingdom.core.quiz.rewards import combo_multiplier, gold_reward


@pytest.mark.parametrize(("streak", "expected"), [(1, 1), (2, 1), (3, 2), (4, 2), (5, 3), (20, 3)])
def test_combo_multiplier(streak, expected):
    assert combo_multiplier(streak) == expected


def test_reward_uses_difficulty_and_combo():
    assert gold_reward(Difficulty.HARD, 1) == 35
    assert gold_reward(Difficulty.EASY, 5) == 30
