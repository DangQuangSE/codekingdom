from dataclasses import dataclass
from datetime import datetime, timedelta

from codekingdom.core.kingdom.constants import HOUR


@dataclass(frozen=True)
class GoldState:
    gold: int
    settled_at: datetime


def settle(state: GoldState, rate_per_hour: int, capacity: int, now: datetime) -> GoldState:
    elapsed = max(now - state.settled_at, timedelta(0))
    earned = rate_per_hour * elapsed // HOUR
    if state.gold + earned >= capacity:
        return GoldState(capacity, max(now, state.settled_at))
    if earned == 0:
        return state
    # Giữ lại phần lẻ, để gọi hàm nhiều lần không làm mất vàng.
    return GoldState(state.gold + earned, state.settled_at + HOUR * earned / rate_per_hour)


def deposit(state: GoldState, amount: int, capacity: int) -> GoldState:
    return GoldState(min(state.gold + amount, max(state.gold, capacity)), state.settled_at)
