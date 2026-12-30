from codekingdom.core.quiz.constants import BASE_GOLD, COMBO_STEPS
from codekingdom.core.quiz.enums import Difficulty


def combo_multiplier(streak: int) -> int:
    return next((multiplier for needed, multiplier in COMBO_STEPS if streak >= needed), 1)


def gold_reward(difficulty: Difficulty, streak: int) -> int:
    return BASE_GOLD[difficulty] * combo_multiplier(streak)
