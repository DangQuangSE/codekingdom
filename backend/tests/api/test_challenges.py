from concurrent.futures import ThreadPoolExecutor

import pytest
from sqlalchemy import func, select

from codekingdom.db.models import Attempt, Kingdom

from .conftest import RIGHT, WRONG
from .test_kingdom import level_of, upgrade
from .test_quiz import ask, reply

pytestmark = pytest.mark.db


@pytest.fixture
def rich_player(player, add_questions, clock):
    """Đủ 180 vàng để nâng Tòa Thị Chính lên cấp 2 (150 vàng)."""
    add_questions(20)
    clock.advance(hours=3)
    return player


def take_turn(client, from_level=1):
    return client.post("/api/challenges", json={"from_level": from_level})


def play_challenge(client, *answers):
    results = []
    for answer in answers:
        turn = take_turn(client).json()
        results.append(reply(client, turn["question"], answer).json()["challenge"])
    return results


def kingdom_of(client):
    return client.get("/api/kingdom").json()


def test_four_right_answers_upgrade_the_town_hall(rich_player):
    results = play_challenge(rich_player, RIGHT, WRONG, RIGHT, RIGHT, RIGHT)
    assert [result["status"] for result in results] == ["open"] * 4 + ["passed"]
    assert results[-1] == {
        "status": "passed",
        "answered": 5,
        "correct": 4,
        "total": 5,
        "pass_mark": 4,
    }
    kingdom = kingdom_of(rich_player)
    assert level_of(kingdom, "town_hall") == 2
    assert (kingdom["gold"], kingdom["has_open_challenge"]) == (30, False)


def test_other_buildings_can_be_upgraded_afterwards(rich_player, clock):
    play_challenge(rich_player, *[RIGHT] * 5)
    clock.advance(hours=1)
    assert level_of(upgrade(rich_player, "academy").json(), "academy") == 2


def test_failing_costs_nothing_and_allows_a_retry_with_new_questions(rich_player, db):
    results = play_challenge(rich_player, RIGHT, RIGHT, RIGHT, WRONG, WRONG)
    assert results[-1]["status"] == "failed"
    kingdom = kingdom_of(rich_player)
    assert (level_of(kingdom, "town_hall"), kingdom["gold"]) == (1, 180)

    assert play_challenge(rich_player, *[RIGHT] * 5)[-1]["status"] == "passed"
    assert db.scalar(select(func.count(Attempt.question_id.distinct()))) == 10


def test_challenge_answers_do_not_touch_combo_or_rewards(rich_player):
    reply(rich_player, ask(rich_player))
    before = kingdom_of(rich_player)
    play_challenge(rich_player, WRONG, RIGHT)
    after = kingdom_of(rich_player)
    for name in ("gold", "knowledge_points", "combo"):
        assert after[name] == before[name]


def test_challenge_and_academy_questions_do_not_mix(rich_player, db):
    learning = ask(rich_player)
    turn = take_turn(rich_player).json()
    assert ask(rich_player) == learning
    assert take_turn(rich_player).json() == turn
    assert set(db.scalars(select(Attempt.context))) == {"learn", "challenge"}


def test_opening_needs_enough_gold(player, add_questions):
    add_questions(5)
    response = take_turn(player)
    assert (response.status_code, response.json()["code"]) == (409, "NOT_ENOUGH_GOLD")


def test_opening_needs_the_current_level(rich_player):
    assert take_turn(rich_player, from_level=2).json()["code"] == "LEVEL_CHANGED"


def test_gold_cannot_be_spent_while_a_challenge_is_open(rich_player, db):
    db.scalars(select(Kingdom)).one().town_hall_level = 2
    db.scalars(select(Kingdom)).one().treasury_level = 2
    db.scalars(select(Kingdom)).one().gold = 400
    db.commit()
    assert take_turn(rich_player, from_level=2).status_code == 200
    assert kingdom_of(rich_player)["has_open_challenge"]
    assert upgrade(rich_player, "academy").json()["code"] == "CHALLENGE_OPEN"


def test_double_click_opens_one_challenge(rich_player):
    with ThreadPoolExecutor(2) as pool:
        first, second = (r.json() for r in pool.map(lambda _: take_turn(rich_player), range(2)))
    assert first == second


def test_last_answer_sent_twice_upgrades_once(rich_player):
    play_challenge(rich_player, *[RIGHT] * 4)
    question = take_turn(rich_player).json()["question"]
    with ThreadPoolExecutor(2) as pool:
        responses = pool.map(lambda _: reply(rich_player, question), range(2))
        assert sorted(response.status_code for response in responses) == [200, 409]
    kingdom = kingdom_of(rich_player)
    assert (level_of(kingdom, "town_hall"), kingdom["gold"]) == (2, 30)


def test_challenge_survives_a_question_shortage(player, add_questions, clock):
    add_questions(2)
    clock.advance(hours=3)
    assert play_challenge(player, *[RIGHT] * 5)[-1]["status"] == "passed"
