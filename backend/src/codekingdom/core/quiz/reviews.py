from dataclasses import dataclass
from datetime import datetime

from codekingdom.core.quiz.constants import REVIEW_GAPS


@dataclass(frozen=True)
class ReviewPlan:
    passed: int
    due_at: datetime | None


def first_plan(now: datetime) -> ReviewPlan:
    return ReviewPlan(0, now + REVIEW_GAPS[0])


def next_plan(passed: int, is_correct: bool, now: datetime) -> ReviewPlan:
    if not is_correct:
        return first_plan(now)
    passed += 1
    if passed == len(REVIEW_GAPS):
        return ReviewPlan(passed, None)
    return ReviewPlan(passed, now + REVIEW_GAPS[passed])
