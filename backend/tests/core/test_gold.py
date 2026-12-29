from datetime import UTC, datetime, timedelta

from codekingdom.core.gold import GoldState, settle

START = datetime(2026, 1, 1, tzinfo=UTC)


def test_gold_grows_with_time():
    settled = settle(GoldState(10, START), 60, 200, START + timedelta(minutes=30))
    assert settled.gold == 40


def test_gold_stops_at_capacity():
    now = START + timedelta(days=30)
    assert settle(GoldState(10, START), 60, 200, now) == GoldState(200, now)


def test_settling_often_loses_nothing():
    state = GoldState(0, START)
    for second in range(1, 3601):
        state = settle(state, 60, 200, START + timedelta(seconds=second))
    assert state.gold == 60


def test_clock_going_backwards_changes_nothing():
    state = GoldState(10, START)
    assert settle(state, 60, 200, START - timedelta(hours=1)) == state
