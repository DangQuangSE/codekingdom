from collections.abc import Iterable

from codekingdom.oracle.constants import SUITABLE_DISTANCE, TARGET_PROBABILITY
from codekingdom.oracle.elo import Ratings, probability


def count_suitable(skill: float, questions: Iterable[tuple[float, float]]) -> int:
    return sum(
        abs(probability(Ratings(skill, difficulty), guess) - TARGET_PROBABILITY)
        <= SUITABLE_DISTANCE
        for difficulty, guess in questions
    )
