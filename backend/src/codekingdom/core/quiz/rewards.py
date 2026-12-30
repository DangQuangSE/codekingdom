from enum import StrEnum


class Difficulty(StrEnum):
    EASY = "EASY"
    MEDIUM = "MEDIUM"
    HARD = "HARD"


BASE_GOLD = {Difficulty.EASY: 10, Difficulty.MEDIUM: 20, Difficulty.HARD: 35}
KNOWLEDGE_POINTS = {Difficulty.EASY: 1, Difficulty.MEDIUM: 2, Difficulty.HARD: 3}

# Thưởng thêm khi vá xong một bug, bằng một câu HARD và không nhân combo.
PATCH_GOLD = BASE_GOLD[Difficulty.HARD]
PATCH_KNOWLEDGE = KNOWLEDGE_POINTS[Difficulty.HARD]


def combo_multiplier(streak: int) -> int:
    """`streak` tính cả câu vừa trả lời đúng."""
    if streak >= 5:
        return 3
    if streak >= 3:
        return 2
    return 1


def gold_reward(difficulty: Difficulty, streak: int) -> int:
    return BASE_GOLD[difficulty] * combo_multiplier(streak)
