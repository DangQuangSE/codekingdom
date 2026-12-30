"""Chọn câu hỏi. Nhận danh sách câu đã lọc sẵn từ database."""

import random
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime, timedelta
from uuid import UUID

REPEAT_GAP = timedelta(days=7)


@dataclass(frozen=True)
class Candidate:
    question_id: UUID
    last_asked_at: datetime | None


def pick_random(candidates: Sequence[Candidate], now: datetime, rng: random.Random) -> Candidate:
    return rng.choice(_not_recent(candidates, now))


def _not_recent(candidates: Sequence[Candidate], now: datetime) -> Sequence[Candidate]:
    """Các câu chưa gặp trong 7 ngày. Hết câu thì rút ngắn dần khoảng này cho tới khi có câu."""
    gap = REPEAT_GAP
    while gap > timedelta(minutes=1):
        fresh = [c for c in candidates if c.last_asked_at is None or now - c.last_asked_at >= gap]
        if fresh:
            return fresh
        gap /= 2
    return candidates
