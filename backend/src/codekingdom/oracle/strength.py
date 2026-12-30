from codekingdom.oracle.constants import MIN_ANSWERS, STRONG_FROM, WEAK_BELOW
from codekingdom.oracle.enums import Strength


def strength_of(rating: float | None, answered_count: int) -> Strength:
    if rating is None or answered_count < MIN_ANSWERS:
        return Strength.UNKNOWN
    if rating < WEAK_BELOW:
        return Strength.WEAK
    return Strength.STRONG if rating >= STRONG_FROM else Strength.AVERAGE
