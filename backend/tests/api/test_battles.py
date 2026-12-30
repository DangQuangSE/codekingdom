from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select

from codekingdom.api.app import app
from codekingdom.db.models import Attempt, Battle, Review, UserSkill

from .conftest import RIGHT, WRONG
from .test_quiz import ask, reply

pytestmark = pytest.mark.db

HARD_HITS_TO_WIN = 5


@pytest.fixture
def fighter(player, add_questions):
    add_questions(20, difficulty="HARD")
    return player


def start(client):
    response = client.post("/api/battles")
    assert response.status_code == 200, response.text
    return response.json()


def state(client, battle):
    return client.get(f"/api/battles/{battle['id']}").json()


def next_question(client, battle):
    return client.post(f"/api/battles/{battle['id']}/questions/next")


def fight(client, battle, *answers):
    return [
        reply(client, next_question(client, battle).json(), answer).json() for answer in answers
    ]


def kingdom_of(client):
    return client.get("/api/kingdom").json()


def test_a_new_battle_starts_at_full_health(fighter):
    battle = start(fighter)
    assert battle.pop("id")
    assert battle == {
        "status": "open",
        "boss_health": 100,
        "boss_max_health": 100,
        "castle_health": 100,
        "castle_max_health": 100,
        "seconds_to_next_hit": 12,
        "scores": [],
        "skill_to_review": None,
    }


def test_health_depends_only_on_the_clock(fighter, clock):
    battle = start(fighter)
    clock.advance(seconds=30)
    now = state(fighter, battle)
    assert (now["castle_health"], now["seconds_to_next_hit"]) == (90, 6)
    assert start(fighter) == now


def test_right_answers_hurt_the_boss_and_wrong_ones_do_not(fighter):
    battle = start(fighter)
    right, wrong = fight(fighter, battle, RIGHT, WRONG)
    assert (right["battle"]["boss_health"], wrong["battle"]["boss_health"]) == (80, 80)
    assert wrong["battle"]["castle_health"] == 100
    assert wrong["correct_answer"] == RIGHT


def test_winning_pays_once_and_shows_the_scores(fighter):
    battle = start(fighter)
    *_, last = fight(fighter, battle, WRONG, *[RIGHT] * HARD_HITS_TO_WIN)
    assert last["battle"]["status"] == "won"
    assert last["battle"]["scores"] == [{"skill": "python_types", "correct": 5, "total": 6}]
    assert last["battle"]["skill_to_review"] == "python_types"
    assert (last["gold_earned"], last["knowledge_earned"]) == (100, 5)
    kingdom = kingdom_of(fighter)
    assert (kingdom["gold"], kingdom["knowledge_points"]) == (100, 5)


def test_a_won_battle_stays_won(fighter, clock):
    battle = start(fighter)
    fight(fighter, battle, *[RIGHT] * HARD_HITS_TO_WIN)
    clock.advance(hours=1)
    after = state(fighter, battle)
    assert (after["status"], after["castle_health"]) == ("won", 100)
    assert next_question(fighter, battle).json()["code"] == "BATTLE_OVER"
    assert start(fighter)["id"] != battle["id"]


def test_last_answer_sent_twice_pays_once(fighter):
    battle = start(fighter)
    fight(fighter, battle, *[RIGHT] * (HARD_HITS_TO_WIN - 1))
    question = next_question(fighter, battle).json()
    with ThreadPoolExecutor(2) as pool:
        responses = pool.map(lambda _: reply(fighter, question), range(2))
        assert sorted(response.status_code for response in responses) == [200, 409]
    assert kingdom_of(fighter)["knowledge_points"] == 5


def test_the_castle_falls_after_four_minutes(fighter, clock):
    battle = start(fighter)
    question = next_question(fighter, battle).json()
    clock.advance(minutes=4)
    late = reply(fighter, question).json()
    assert (late["battle"]["status"], late["battle"]["boss_health"]) == ("lost", 100)
    assert (late["gold_earned"], late["knowledge_earned"]) == (0, 0)
    response = next_question(fighter, battle)
    assert (response.status_code, response.json()["code"]) == (409, "BATTLE_OVER")


def test_a_lost_battle_makes_room_for_a_new_one(fighter, clock, db):
    lost = start(fighter)
    clock.advance(minutes=5)
    fresh = start(fighter)
    assert (fresh["id"] != lost["id"], fresh["castle_health"]) == (True, 100)
    assert state(fighter, lost)["status"] == "lost"
    assert db.scalar(select(func.count(Battle.id)).where(Battle.finished_at.is_(None))) == 1


def test_double_click_starts_one_battle_with_one_question(fighter):
    with ThreadPoolExecutor(2) as pool:
        first, second = pool.map(lambda _: start(fighter), range(2))
        assert first["id"] == second["id"]
        questions = [r.json() for r in pool.map(lambda _: next_question(fighter, first), range(2))]
    assert questions[0] == questions[1]


def test_battle_answers_change_neither_skill_nor_combo_nor_notebook(fighter, db):
    reply(fighter, ask(fighter))
    rating = db.scalars(select(UserSkill.rating).order_by(UserSkill.skill)).all()
    combo = kingdom_of(fighter)["combo"]
    fight(fighter, start(fighter), WRONG, RIGHT)
    assert db.scalars(select(UserSkill.rating).order_by(UserSkill.skill)).all() == rating
    assert kingdom_of(fighter)["combo"] == combo
    assert db.scalar(select(func.count(Review.id))) == 0


def test_questions_do_not_repeat_or_mix_with_the_academy(fighter, db):
    learning = ask(fighter)
    battle = start(fighter)
    fight(fighter, battle, *[WRONG] * 10)
    assert ask(fighter) == learning
    asked = db.scalars(select(Attempt.question_id).where(Attempt.battle_id.is_not(None))).all()
    assert len(asked) == len(set(asked)) == 10


def test_another_player_cannot_see_the_battle(fighter):
    battle = start(fighter)
    with TestClient(app) as stranger:
        stranger.post("/api/session/guest")
        assert stranger.get(f"/api/battles/{battle['id']}").status_code == 404
        assert next_question(stranger, battle).status_code == 404
    assert fighter.get(f"/api/battles/{uuid4()}").json()["code"] == "BATTLE_NOT_FOUND"
