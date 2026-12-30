from datetime import UTC, datetime, timedelta

import pytest

from codekingdom.core.battle.fight import castle_health, seconds_to_next_hit, strike_boss
from codekingdom.core.quiz.enums import Difficulty

START = datetime(2026, 1, 1, tzinfo=UTC)


@pytest.mark.parametrize(
    ("seconds", "health", "next_hit"),
    [(0, 100, 12), (11.5, 100, 1), (12, 95, 12), (30, 90, 6), (239, 5, 1), (240, 0, 12)],
)
def test_the_boss_hits_every_twelve_seconds(seconds, health, next_hit):
    now = START + timedelta(seconds=seconds)
    assert castle_health(START, now) == health
    assert seconds_to_next_hit(START, now) == next_hit


def test_the_castle_never_goes_below_zero():
    assert castle_health(START, START + timedelta(days=1)) == 0


def test_a_clock_moving_back_does_not_heal_the_castle():
    assert castle_health(START, START - timedelta(minutes=1)) == 100


@pytest.mark.parametrize(
    ("difficulty", "left"), [(Difficulty.EASY, 90), (Difficulty.MEDIUM, 85), (Difficulty.HARD, 80)]
)
def test_harder_questions_hurt_more(difficulty, left):
    assert strike_boss(100, difficulty) == left


def test_boss_health_stops_at_zero():
    assert strike_boss(5, Difficulty.HARD) == 0
