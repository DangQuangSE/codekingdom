"""Vàng sinh ra theo thời gian, tính khi cần thay vì chạy bộ đếm."""

from dataclasses import dataclass
from datetime import datetime, timedelta

HOUR = timedelta(hours=1)


@dataclass(frozen=True)
class GoldState:
    gold: int
    settled_at: datetime


def settle(state: GoldState, rate_per_hour: int, capacity: int, now: datetime) -> GoldState:
    """Cộng số vàng nguyên đã sinh ra tính đến `now`.

    `settled_at` chỉ tiến đúng bằng thời gian đã đổi thành vàng. Phần lẻ được giữ lại, nên
    gọi hàm này nhiều lần không làm người chơi mất vàng.
    """
    elapsed = max(now - state.settled_at, timedelta(0))
    earned = rate_per_hour * elapsed // HOUR
    if state.gold + earned >= capacity:
        return GoldState(capacity, max(now, state.settled_at))
    if earned == 0:
        return state
    return GoldState(state.gold + earned, state.settled_at + HOUR * earned / rate_per_hour)


def deposit(state: GoldState, amount: int, capacity: int) -> GoldState:
    """Cộng thưởng. Phần vượt sức chứa bị mất."""
    return GoldState(min(state.gold + amount, max(state.gold, capacity)), state.settled_at)
