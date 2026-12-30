from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select

from codekingdom.api.app import app
from codekingdom.db.models import Attempt

from .conftest import RIGHT, WRONG

pytestmark = pytest.mark.db


def ask(client):
    response = client.post("/api/questions/next")
    assert response.status_code == 200, response.text
    return response.json()


def reply(client, question, answer=RIGHT):
    return client.post(f"/api/attempts/{question['attempt_id']}/answer", json={"answer": answer})


def play(client, *answers):
    return [reply(client, ask(client), answer).json() for answer in answers]


def test_question_is_shown_without_its_answer(player, add_questions):
    add_questions(difficulty="HARD", code="x = 1")
    question = ask(player)
    assert question.pop("attempt_id")
    assert question == {
        "context": "learn",
        "skill": "python_types",
        "kind": "knowledge",
        "difficulty": "HARD",
        "prompt": "Câu hỏi",
        "code": "x = 1",
        "options": [RIGHT, WRONG, "sai 2", "sai 3"],
    }


def test_no_questions_yet(player, add_questions):
    add_questions(is_active=False)
    response = player.post("/api/questions/next")
    assert (response.status_code, response.json()["code"]) == (409, "NO_QUESTIONS")


def test_unanswered_question_comes_back(player, add_questions, clock, db):
    add_questions(20)
    first = ask(player)
    clock.advance(days=2)
    assert ask(player) == first
    assert db.scalar(select(func.count()).select_from(Attempt)) == 1


def test_double_click_asks_only_once(player, add_questions, db):
    add_questions(20)
    with ThreadPoolExecutor(2) as pool:
        first, second = pool.map(lambda _: ask(player), range(2))
    assert first == second
    assert db.scalar(select(func.count()).select_from(Attempt)) == 1


def test_attempt_records_what_the_evaluation_needs(player, add_questions, clock, db):
    add_questions()
    asked_at = clock.now
    question = ask(player)
    clock.advance(seconds=9)
    reply(player, question, WRONG)
    attempt = db.scalars(select(Attempt)).one()
    assert (attempt.context, attempt.model_version) == ("learn", "elo-1")
    assert attempt.is_random in (True, False)
    assert 0.25 < attempt.predicted_p < 1
    assert (attempt.asked_at, attempt.answered_at) == (asked_at, clock.now)
    assert (attempt.answer, attempt.is_correct) == (WRONG, False)


def test_right_answer_earns_gold_and_knowledge(player, add_questions):
    add_questions(difficulty="HARD")
    result = reply(player, ask(player)).json()
    assert result == {
        "is_correct": True,
        "correct_answer": RIGHT,
        "explanation": "Giải thích",
        "gold_earned": 35,
        "gold_lost": 0,
        "knowledge_earned": 3,
        "combo": 1,
        "challenge": None,
        "review": None,
        "battle": None,
    }
    kingdom = player.get("/api/kingdom").json()
    assert (kingdom["gold"], kingdom["knowledge_points"], kingdom["combo"]) == (35, 3, 1)


def test_combo_multiplies_gold_until_a_mistake(player, add_questions):
    add_questions(10)
    results = play(player, RIGHT, RIGHT, RIGHT, RIGHT, RIGHT, WRONG, RIGHT)
    assert [result["gold_earned"] for result in results] == [10, 10, 20, 20, 30, 0, 10]
    assert [result["combo"] for result in results] == [1, 2, 3, 4, 5, 0, 1]


def test_wrong_answer_costs_nothing_but_the_combo(player, add_questions):
    add_questions(2)
    play(player, RIGHT, WRONG)
    kingdom = player.get("/api/kingdom").json()
    assert (kingdom["gold"], kingdom["knowledge_points"], kingdom["combo"]) == (10, 1, 0)


def test_reward_that_does_not_fit_is_reported_as_lost(player, add_questions, clock):
    add_questions(difficulty="HARD")
    clock.advance(hours=3)  # 180 trên 200 vàng
    result = reply(player, ask(player)).json()
    assert (result["gold_earned"], result["gold_lost"]) == (20, 15)
    assert player.get("/api/kingdom").json()["gold"] == 200


def test_answering_twice_at_once_pays_once(player, add_questions):
    add_questions()
    question = ask(player)
    with ThreadPoolExecutor(2) as pool:
        statuses = [r.status_code for r in pool.map(lambda _: reply(player, question), range(2))]
    assert sorted(statuses) == [200, 409]
    assert player.get("/api/kingdom").json()["gold"] == 10


def test_cannot_answer_a_question_of_someone_else(player, add_questions):
    add_questions()
    question = ask(player)
    with TestClient(app) as stranger:
        stranger.post("/api/session/guest")
        assert reply(stranger, question).status_code == 404
    assert reply(player, {"attempt_id": uuid4()}).status_code == 404
    assert reply(player, question).status_code == 200


def test_typed_answer(player, add_questions):
    add_questions(kind="output", code="...", options=None, correct_answer="1\n2")
    question = ask(player)
    assert question["options"] is None
    assert reply(player, question, "1 \r\n2\n").json()["is_correct"]
