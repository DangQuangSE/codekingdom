import math
from datetime import datetime, timedelta

from codekingdom.core.battle.constants import (
    ANSWER_DAMAGE,
    CASTLE_HEALTH,
    HIT_DAMAGE,
    HIT_INTERVAL,
)
from codekingdom.core.quiz.enums import Difficulty


def castle_health(started_at: datetime, now: datetime) -> int:
    hits = _elapsed(started_at, now) // HIT_INTERVAL
    return max(0, CASTLE_HEALTH - HIT_DAMAGE * hits)


def seconds_to_next_hit(started_at: datetime, now: datetime) -> int:
    return math.ceil((HIT_INTERVAL - _elapsed(started_at, now) % HIT_INTERVAL).total_seconds())


def strike_boss(health: int, difficulty: Difficulty) -> int:
    return max(0, health - ANSWER_DAMAGE[difficulty])


def _elapsed(started_at: datetime, now: datetime) -> timedelta:
    return max(now - started_at, timedelta(0))
