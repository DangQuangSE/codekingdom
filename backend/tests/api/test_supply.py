from datetime import timedelta

import pytest

from codekingdom.core.quiz.enums import Difficulty
from codekingdom.core.skills.enums import Skill
from codekingdom.services.content.constants import LOW_SUPPLY
from codekingdom.services.content.supply import measure_supply

from .conftest import WRONG

pytestmark = pytest.mark.db


def answer_one(player):
    attempt = player.post("/api/questions/next").json()
    path = f"/api/attempts/{attempt['attempt_id']}/answer"
    assert player.post(path, json={"answer": WRONG}).status_code == 200


def python_types(db, now):
    return next(s for s in measure_supply(db, now) if s.skill is Skill.PYTHON_TYPES)


def test_active_questions_are_counted_by_difficulty(db, add_questions, clock):
    add_questions(2, difficulty="EASY")
    add_questions(3, difficulty="HARD")
    add_questions(4, is_active=False)
    supply = python_types(db, clock.now)
    assert supply.questions == {Difficulty.EASY: 2, Difficulty.MEDIUM: 0, Difficulty.HARD: 3}
    assert (supply.players, supply.running_out) == (0, 0)


def test_seen_questions_do_not_count_until_a_week_later(db, player, add_questions, clock):
    add_questions(LOW_SUPPLY, difficulty_rating=1150)
    answer_one(player)
    clock.advance(minutes=1)
    supply = python_types(db, clock.now)
    assert (supply.players, supply.running_out) == (1, 1)
    assert python_types(db, clock.now + timedelta(days=8)).running_out == 0


def test_players_who_left_are_not_counted(db, player, add_questions, clock):
    add_questions(1)
    answer_one(player)
    assert python_types(db, clock.now + timedelta(days=31)).players == 0
