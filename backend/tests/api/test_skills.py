from concurrent.futures import ThreadPoolExecutor

import pytest
from sqlalchemy import select

from codekingdom.db.models import Kingdom

from .conftest import WRONG
from .test_quiz import play

pytestmark = pytest.mark.db


def unlocked(skill_map):
    return {skill["name"] for skill in skill_map["skills"] if skill["is_unlocked"]}


def unlock(client, name="python_functions"):
    return client.post(f"/api/skills/{name}/unlock")


@pytest.fixture
def give_points(player, db):
    def give(points):
        db.scalars(select(Kingdom)).one().knowledge_points = points
        db.commit()

    return give


def points_of(client):
    return client.get("/api/kingdom").json()["knowledge_points"]


def test_new_player_starts_with_two_skills(player):
    skill_map = player.get("/api/skills").json()
    assert len(skill_map["skills"]) == 8
    assert unlocked(skill_map) == {"python_types", "sql_join"}


def test_unlocking_spends_points(player, give_points):
    give_points(13)
    skill_map = unlock(player).json()
    assert unlocked(skill_map) == {"python_types", "sql_join", "python_functions"}
    assert player.get("/api/skills").json() == skill_map
    assert points_of(player) == 3


@pytest.mark.parametrize(
    ("name", "points", "code"),
    [
        ("python_functions", 9, "NOT_ENOUGH_KNOWLEDGE"),
        ("python_types", 50, "SKILL_ALREADY_UNLOCKED"),
    ],
)
def test_unlock_is_refused(player, give_points, name, points, code):
    give_points(points)
    response = unlock(player, name)
    assert (response.status_code, response.json()["code"]) == (409, code)
    assert points_of(player) == points


def test_double_click_pays_once(player, give_points):
    give_points(25)
    with ThreadPoolExecutor(2) as pool:
        statuses = [r.status_code for r in pool.map(lambda _: unlock(player), range(2))]
    assert sorted(statuses) == [200, 409]
    assert points_of(player) == 15


def test_questions_only_come_from_unlocked_skills(player, add_questions, give_points):
    add_questions(5, skill="python_functions")
    assert player.post("/api/questions/next").json()["code"] == "NO_QUESTIONS"
    give_points(10)
    unlock(player)
    assert player.post("/api/questions/next").json()["skill"] == "python_functions"


def skill_of(client, name):
    skills = client.get("/api/skills").json()["skills"]
    return next(skill for skill in skills if skill["name"] == name)


def test_skill_map_shows_what_the_oracle_learned(player, add_questions):
    add_questions(10, difficulty_rating=1200)
    fresh = skill_of(player, "python_types")
    assert (fresh["strength"], fresh["rating"], fresh["answered_count"]) == ("unknown", None, 0)

    play(player, *[WRONG] * 5)
    weak = skill_of(player, "python_types")
    assert (weak["strength"], weak["answered_count"]) == ("weak", 5)
    assert weak["rating"] < 1150
    assert skill_of(player, "sql_null")["is_unlocked"] is False
