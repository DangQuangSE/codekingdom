from datetime import timedelta

from codekingdom.core.quiz.enums import Difficulty

# Đổi công thức hay hằng số Elo thì đổi tên phiên bản, vì `attempts` ghi lại nó để đánh giá.
MODEL_VERSION = "elo-1"

STARTING_SKILL = 1200.0
STARTING_DIFFICULTY = {Difficulty.EASY: 1000.0, Difficulty.MEDIUM: 1200.0, Difficulty.HARD: 1400.0}
PLAYER_K = 32
QUESTION_K = 16
SCALE = 400

TARGET_PROBABILITY = 0.7
PROBABILITY_DECIMALS = 3
SUITABLE_DISTANCE = 0.15
WEAKEST_SKILL_SHARE = 0.5
BOSS_WEAKEST_SKILL_SHARE = 0.6
RANDOM_SHARE = 0.1

REPEAT_GAP = timedelta(days=7)
SHORTEST_GAP = timedelta(minutes=1)
TEMPLATE_GAP = timedelta(days=1)

MIN_ANSWERS = 5
WEAK_BELOW = 1150
STRONG_FROM = 1300
