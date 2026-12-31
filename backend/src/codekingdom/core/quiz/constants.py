from datetime import timedelta

from codekingdom.core.quiz.enums import AttemptContext, Difficulty

CHOICE_COUNT = 4
ACADEMY_CONTEXTS = (AttemptContext.LEARN, AttemptContext.REVIEW)

BASE_GOLD = {Difficulty.EASY: 10, Difficulty.MEDIUM: 20, Difficulty.HARD: 35}
KNOWLEDGE_POINTS = {Difficulty.EASY: 1, Difficulty.MEDIUM: 2, Difficulty.HARD: 3}

# (số câu đúng liên tiếp tối thiểu, hệ số nhân vàng), mốc cao đứng trước
COMBO_STEPS = ((5, 3), (3, 2))

PATCH_GOLD = BASE_GOLD[Difficulty.HARD]
PATCH_KNOWLEDGE = KNOWLEDGE_POINTS[Difficulty.HARD]

REVIEW_GAPS = (timedelta(days=1), timedelta(days=3), timedelta(days=7))
