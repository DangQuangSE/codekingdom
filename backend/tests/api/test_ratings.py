import random

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from codekingdom.api.app import app
from codekingdom.api.deps import get_rng
from codekingdom.db.models import Attempt, Question, UserSkill

from .conftest import RIGHT, WRONG
from .test_quiz import ask, play, reply

pytestmark = pytest.mark.db


@pytest.fixture
def fixed_rng(client):
    rng = random.Random(1)
    app.dependency_overrides[get_rng] = lambda: rng


def rating_of(db, skill="python_types"):
    db.rollback()
    return db.scalar(select(UserSkill.rating).where(UserSkill.skill == skill))


def test_answer_moves_player_and_question_in_opposite_directions(player, add_questions, db):
    [question] = add_questions(difficulty_rating=1200)
    play(player, RIGHT)
    assert rating_of(db) == 1212
    assert db.get_one(Question, question.id, populate_existing=True).difficulty_rating == 1194
    assert db.scalar(select(UserSkill.answered_count).where(UserSkill.rating.is_not(None))) == 1


def test_prediction_is_made_before_the_answer(player, add_questions, db):
    add_questions(2, difficulty_rating=1200)
    play(player, RIGHT, WRONG)
    attempts = db.scalars(select(Attempt).order_by(Attempt.asked_at, Attempt.answered_at)).all()
    assert {attempt.model_version for attempt in attempts} == {"elo-1"}
    predictions = sorted(attempt.predicted_p for attempt in attempts)
    assert predictions[0] == 0.625
    assert predictions[1] > 0.625


def test_challenge_answers_also_teach_the_oracle(player, add_questions, db, clock):
    add_questions(5)
    clock.advance(hours=3)
    turn = player.post("/api/challenges", json={"from_level": 1}).json()
    reply(player, turn["question"], WRONG)
    assert rating_of(db) < 1200


def test_strong_and_weak_players_get_different_questions(client, add_questions, clock, fixed_rng):
    names = {rating: str(rating) for rating in range(900, 1500, 20)}
    for rating, name in names.items():
        add_questions(difficulty_rating=rating, prompt=name)

    def average_after(answer):
        with TestClient(app) as learner:
            learner.post("/api/session/guest")
            play(learner, *[answer] * 8)
            clock.advance(days=8)
            asked = []
            for _ in range(5):
                question = ask(learner)
                asked.append(int(question["prompt"]))
                reply(learner, question, answer)
            return sum(asked) / len(asked)

    assert average_after(RIGHT) - average_after(WRONG) > 150
