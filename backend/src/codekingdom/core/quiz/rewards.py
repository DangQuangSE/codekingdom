from codekingdom.core.quiz.constants import BASE_GOLD, DOUBLE_GOLD_STREAK, TRIPLE_GOLD_STREAK
from codekingdom.core.quiz.enums import Difficulty


def combo_multiplier(streak: int) -> int:
    if streak >= TRIPLE_GOLD_STREAK:
        return 3
    if streak >= DOUBLE_GOLD_STREAK:
        return 2
    return 1


def gold_reward(difficulty: Difficulty, streak: int) -> int:
    return BASE_GOLD[difficulty] * combo_multiplier(streak)
