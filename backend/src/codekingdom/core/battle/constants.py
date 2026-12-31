from datetime import timedelta

from codekingdom.core.quiz.enums import Difficulty

BOSS_HEALTH = 100
ANSWER_DAMAGE = {Difficulty.EASY: 10, Difficulty.MEDIUM: 15, Difficulty.HARD: 20}

CASTLE_HEALTH = 100
HIT_INTERVAL = timedelta(seconds=12)
HIT_DAMAGE = 5

VICTORY_GOLD = 100
VICTORY_KNOWLEDGE = 5
