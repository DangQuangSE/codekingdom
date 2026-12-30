"""Elo có tính khả năng đoán mò. Game và phần đánh giá model dùng chung file này."""

from collections.abc import Collection
from dataclasses import dataclass

from codekingdom.core.quiz.questions import CHOICE_COUNT
from codekingdom.core.quiz.rewards import Difficulty

# Đổi công thức hay hằng số thì đổi tên phiên bản, vì `attempts` ghi lại nó để đánh giá.
MODEL_VERSION = "elo-1"

STARTING_SKILL = 1200.0
STARTING_DIFFICULTY = {Difficulty.EASY: 1000.0, Difficulty.MEDIUM: 1200.0, Difficulty.HARD: 1400.0}
PLAYER_K = 32
QUESTION_K = 16
SCALE = 400


@dataclass(frozen=True)
class Ratings:
    skill: float
    difficulty: float


def guess_chance(has_options: bool) -> float:
    return 1 / CHOICE_COUNT if has_options else 0.0


def probability(ratings: Ratings, guess: float) -> float:
    """Xác suất trả lời đúng, gồm cả khả năng đoán trúng."""
    knows = 1 / (1 + 10 ** ((ratings.difficulty - ratings.skill) / SCALE))
    return guess + (1 - guess) * knows


def update(ratings: Ratings, guess: float, is_correct: bool) -> Ratings:
    surprise = float(is_correct) - probability(ratings, guess)
    return Ratings(
        skill=ratings.skill + PLAYER_K * surprise,
        difficulty=ratings.difficulty - QUESTION_K * surprise,
    )


def starting_skill(same_topic: Collection[float]) -> float:
    """Kỹ năng chưa có lượt trả lời thì đoán theo các kỹ năng cùng chủ đề."""
    return sum(same_topic) / len(same_topic) if same_topic else STARTING_SKILL
