"""Lịch ôn của Sổ Sửa Bug: đúng cả ba lần, cách nhau 1, 3 và 7 ngày, thì bug được vá."""

from dataclasses import dataclass
from datetime import datetime, timedelta

REVIEW_GAPS = (timedelta(days=1), timedelta(days=3), timedelta(days=7))


@dataclass(frozen=True)
class ReviewPlan:
    """`passed` là số lần ôn đúng liên tiếp. `due_at` là None khi bug đã vá."""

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
