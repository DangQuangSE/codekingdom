"""Diễn giải điểm Elo thành lời cho người chơi."""

from enum import StrEnum

# Ít câu quá thì điểm còn dao động mạnh, chưa nên kết luận.
MIN_ANSWERS = 5
WEAK_BELOW = 1150
STRONG_FROM = 1300


class Strength(StrEnum):
    UNKNOWN = "unknown"
    WEAK = "weak"
    AVERAGE = "average"
    STRONG = "strong"


def strength_of(rating: float | None, answered_count: int) -> Strength:
    if rating is None or answered_count < MIN_ANSWERS:
        return Strength.UNKNOWN
    if rating < WEAK_BELOW:
        return Strength.WEAK
    return Strength.STRONG if rating >= STRONG_FROM else Strength.AVERAGE
