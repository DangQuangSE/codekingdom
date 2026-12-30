from collections.abc import Collection
from dataclasses import dataclass

from codekingdom.core.quiz.constants import CHOICE_COUNT
from codekingdom.oracle.constants import PLAYER_K, QUESTION_K, SCALE, STARTING_SKILL


@dataclass(frozen=True)
class Ratings:
    skill: float
    difficulty: float


def guess_chance(has_options: bool) -> float:
    return 1 / CHOICE_COUNT if has_options else 0.0


def probability(ratings: Ratings, guess: float) -> float:
    knows = 1 / (1 + 10 ** ((ratings.difficulty - ratings.skill) / SCALE))
    return guess + (1 - guess) * knows


def update(ratings: Ratings, guess: float, is_correct: bool) -> Ratings:
    surprise = float(is_correct) - probability(ratings, guess)
    return Ratings(
        skill=ratings.skill + PLAYER_K * surprise,
        difficulty=ratings.difficulty - QUESTION_K * surprise,
    )


def starting_skill(same_topic: Collection[float]) -> float:
    return sum(same_topic) / len(same_topic) if same_topic else STARTING_SKILL
