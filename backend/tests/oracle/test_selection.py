import random
from datetime import UTC, datetime, timedelta
from uuid import UUID

from codekingdom.oracle.selection import Candidate, pick_random

NOW = datetime(2026, 1, 31, tzinfo=UTC)


def candidate(number, days_ago=None):
    asked_at = None if days_ago is None else NOW - timedelta(days=days_ago)
    return Candidate(UUID(int=number), asked_at)


def picked_numbers(candidates):
    rng = random.Random(1)
    return {pick_random(candidates, NOW, rng).question_id.int for _ in range(200)}


def test_questions_seen_this_week_are_skipped():
    assert picked_numbers([candidate(1), candidate(2, 6), candidate(3, 7)]) == {1, 3}


def test_gap_shrinks_when_everything_was_seen():
    assert picked_numbers([candidate(1, 5), candidate(2, 1), candidate(3, 0)]) == {1}


def test_a_question_is_always_available():
    assert picked_numbers([candidate(1, 0)]) == {1}
