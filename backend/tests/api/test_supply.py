from datetime import timedelta

import pytest
from fastapi.testclient import TestClient

from codekingdom.api.app import app
from codekingdom.core.quiz.enums import Difficulty
from codekingdom.core.skills.enums import Skill
from codekingdom.services.content import supply as supply_module
from codekingdom.services.content import supply_command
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


def test_only_the_latest_players_are_measured(db, player, add_questions, clock, monkeypatch):
    add_questions(LOW_SUPPLY, difficulty_rating=1150)
    answer_one(player)
    clock.advance(days=8)
    with TestClient(app) as newcomer:
        newcomer.post("/api/session/guest")
        answer_one(newcomer)
    clock.advance(minutes=1)
    # Người cũ đã đủ 7 ngày nên không thiếu câu, người mới thì thiếu.
    everyone = python_types(db, clock.now)
    assert (everyone.players, everyone.running_out) == (2, 1)
    monkeypatch.setattr(supply_module, "MAX_REPORTED_PLAYERS", 1)
    latest = python_types(db, clock.now)
    assert (latest.players, latest.running_out) == (1, 1)


def test_the_command_prints_every_skill(db, add_questions, capsys):
    add_questions(2, difficulty="HARD")
    assert supply_command.main() == 0
    lines = capsys.readouterr().out.splitlines()
    assert lines[1].split() == ["python_types", "0", "0", "2", "0", "0"]
    assert {line.split()[0] for line in lines[1:9]} == set(Skill)
