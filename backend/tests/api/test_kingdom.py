from concurrent.futures import ThreadPoolExecutor

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import func, select

from codekingdom.db.models import Kingdom, User

from .conftest import BACKEND

pytestmark = pytest.mark.db


def level_of(kingdom, name):
    return next(b["level"] for b in kingdom["buildings"] if b["name"] == name)


def upgrade(client, name, from_level=1):
    return client.post(f"/api/buildings/{name}/upgrade", json={"from_level": from_level})


def raise_town_hall(db):
    db.scalars(select(Kingdom)).one().town_hall_level = 2
    db.commit()


def test_models_match_migrations(engine):
    command.check(Config(BACKEND / "alembic.ini"))


def test_kingdom_needs_a_session(client):
    response = client.get("/api/kingdom")
    assert response.status_code == 401
    assert response.json()["code"] == "NOT_SIGNED_IN"


def test_starting_twice_keeps_the_same_guest(player, db):
    assert player.post("/api/session/guest").status_code == 204
    assert db.scalar(select(func.count()).select_from(User)) == 1


def test_expired_session_is_rejected(player, clock):
    clock.advance(days=30)
    assert player.get("/api/kingdom").status_code == 401


def test_gold_accrues_between_visits(player, clock):
    clock.advance(hours=1)
    kingdom = player.get("/api/kingdom").json()
    assert (kingdom["gold"], kingdom["gold_capacity"]) == (60, 200)


def test_upgrade_spends_gold(player, db, clock):
    raise_town_hall(db)
    clock.advance(hours=2)
    kingdom = upgrade(player, "academy").json()
    assert level_of(kingdom, "academy") == 2
    assert (kingdom["gold"], kingdom["gold_rate_per_hour"]) == (40, 120)
    assert player.get("/api/kingdom").json() == kingdom


@pytest.mark.parametrize(
    ("building", "from_level", "code"),
    [
        ("town_hall", 1, "CHALLENGE_REQUIRED"),
        ("academy", 1, "LEVEL_CAPPED"),
        ("academy", 2, "LEVEL_CHANGED"),
    ],
)
def test_upgrade_is_refused(player, building, from_level, code):
    response = upgrade(player, building, from_level)
    assert (response.status_code, response.json()["code"]) == (409, code)


def test_upgrade_needs_enough_gold(player, db):
    raise_town_hall(db)
    assert upgrade(player, "academy").json()["code"] == "NOT_ENOUGH_GOLD"


def test_double_click_upgrades_once(player, db, clock):
    raise_town_hall(db)
    clock.advance(hours=3)
    with ThreadPoolExecutor(2) as pool:
        statuses = list(pool.map(lambda _: upgrade(player, "academy").status_code, range(2)))
    assert sorted(statuses) == [200, 409]
    assert player.get("/api/kingdom").json()["gold"] == 100


def test_questions_are_not_built_yet(player):
    assert player.post("/api/questions/next").status_code == 501
