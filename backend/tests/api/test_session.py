from concurrent.futures import ThreadPoolExecutor

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select

from codekingdom.api.app import app
from codekingdom.db.models import Kingdom, LoginSession, User

pytestmark = pytest.mark.db

AN = {"username": "An_2048", "password": "matkhau123"}
WRONG = AN | {"password": "sai mat khau"}


def register(client, credentials=AN):
    return client.post("/api/session/register", json=credentials)


def log_in(client, credentials=AN):
    return client.post("/api/session/login", json=credentials)


def code_of(response):
    return (response.status_code, response.json()["code"])


@pytest.fixture
def other_device(client):
    """Trình duyệt khác: cùng server nhưng không có cookie của `client`."""
    with TestClient(app) as test_client:
        yield test_client


def test_guest_has_no_username(player):
    assert player.get("/api/session").json() == {"username": None}


def test_registering_keeps_the_guest_progress(player, clock, db):
    clock.advance(hours=1)
    assert register(player).status_code == 204
    assert player.get("/api/session").json() == {"username": "an_2048"}
    assert player.get("/api/kingdom").json()["gold"] == 60
    assert db.scalar(select(func.count()).select_from(Kingdom)) == 1


def test_registering_without_playing_first(client):
    assert register(client).status_code == 204
    assert client.get("/api/kingdom").status_code == 200


def test_other_device_sees_the_same_kingdom(player, other_device, db):
    register(player)
    db.scalars(select(Kingdom)).one().gold = 77
    db.commit()
    assert log_in(other_device, AN | {"username": "AN_2048"}).status_code == 204
    assert other_device.get("/api/kingdom").json()["gold"] == 77


@pytest.mark.parametrize(
    ("change", "code"),
    [
        ({"username": "có dấu"}, "INVALID_USERNAME"),
        ({"password": "ngan"}, "INVALID_PASSWORD"),
    ],
)
def test_invalid_credentials_are_refused(player, change, code):
    assert code_of(register(player, AN | change)) == (400, code)


def test_username_is_unique(player, other_device):
    register(player)
    assert code_of(register(other_device, AN | {"username": "AN_2048"})) == (409, "USERNAME_TAKEN")


def test_registering_twice_does_not_rename_the_account(player):
    register(player)
    response = register(player, AN | {"username": "another"})
    assert code_of(response) == (409, "ALREADY_REGISTERED")


def test_two_tabs_registering_never_overwrite_each_other(player, db):
    """Mỗi lần báo thành công phải ứng với một tài khoản còn giữ đúng tên đó."""
    token = player.cookies["ck_session"]

    def register_as(name):
        with TestClient(app, cookies={"ck_session": token}) as tab:
            return name, register(tab, AN | {"username": name}).status_code

    with ThreadPoolExecutor(2) as pool:
        results = list(pool.map(register_as, ["first", "second"]))
    succeeded = {name for name, status in results if status == 204}
    assert succeeded
    assert set(db.scalars(select(User.username))) == succeeded


def test_wrong_password_and_unknown_name_look_the_same(player, other_device):
    register(player)
    unknown = log_in(other_device, AN | {"username": "nobody"})
    assert code_of(unknown) == (403, "WRONG_CREDENTIALS")
    assert log_in(other_device, WRONG).json() == unknown.json()


def test_too_many_wrong_passwords_block_the_account(player, other_device, clock):
    register(player)
    for _ in range(5):
        assert log_in(other_device, WRONG).status_code == 403
    assert code_of(log_in(other_device)) == (429, "LOGIN_BLOCKED")
    clock.advance(minutes=15)
    assert log_in(other_device).status_code == 204


def test_parallel_guesses_are_all_counted(player, other_device):
    register(player)
    with ThreadPoolExecutor(5) as pool:
        list(pool.map(lambda _: log_in(other_device, WRONG), range(5)))
    assert log_in(other_device).status_code == 429


def test_successful_login_resets_the_counter(player, other_device):
    register(player)
    for _ in range(2):
        for _ in range(4):
            log_in(other_device, WRONG)
        assert log_in(other_device).status_code == 204


def test_logging_out_ends_the_session_on_the_server(player):
    token = player.cookies["ck_session"]
    assert player.post("/api/session/logout").status_code == 204
    assert "ck_session" not in player.cookies
    player.cookies["ck_session"] = token
    assert player.get("/api/kingdom").status_code == 401


def test_logging_in_replaces_the_old_token(player, db):
    old_token = player.cookies["ck_session"]
    register(player)
    log_in(player)
    assert player.cookies["ck_session"] != old_token
    assert db.scalar(select(func.count()).select_from(LoginSession)) == 1


def test_password_is_stored_hashed(player, db):
    register(player)
    stored = db.scalars(select(User.password_hash)).one()
    assert stored.startswith("$argon2id$")
    assert AN["password"] not in stored
