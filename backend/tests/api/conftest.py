import itertools
import os
from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import UUID

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import make_url, text
from sqlalchemy.orm import Session

from codekingdom.api.app import app
from codekingdom.api.deps import get_now
from codekingdom.db.models import Base, Question
from codekingdom.db.session import get_engine
from codekingdom.settings import get_settings

RIGHT = "đúng"
WRONG = "sai 1"
BACKEND = Path(__file__).parents[2]


class Clock:
    def __init__(self) -> None:
        self.now = datetime(2026, 1, 1, tzinfo=UTC)

    def advance(self, **delta: float) -> None:
        self.now += timedelta(**delta)


@pytest.fixture(scope="session")
def engine():
    url = os.environ.get("TEST_DATABASE_URL")
    if not url:
        pytest.skip("Chưa đặt TEST_DATABASE_URL")
    # Test xóa sạch dữ liệu, nên chỉ được chạy trên database dành riêng cho test.
    assert (make_url(url).database or "").endswith("_test"), "Tên database phải kết thúc bằng _test"
    os.environ["DATABASE_URL"] = url
    get_settings.cache_clear()
    get_engine.cache_clear()
    command.upgrade(Config(BACKEND / "alembic.ini"), "head")
    return get_engine()


@pytest.fixture
def db(engine):
    tables = ", ".join(table.name for table in Base.metadata.sorted_tables)
    with engine.begin() as connection:
        connection.execute(text(f"TRUNCATE {tables}"))
    with Session(engine) as session:
        yield session


@pytest.fixture
def clock():
    return Clock()


@pytest.fixture
def client(db, clock):
    app.dependency_overrides[get_now] = lambda: clock.now
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def player(client):
    assert client.post("/api/session/guest").status_code == 204
    return client


@pytest.fixture
def add_questions(db):
    """Thêm câu trắc nghiệm có đáp án đúng là `RIGHT`."""

    ids = itertools.count(1)

    def add(count=1, **fields):
        defaults = {
            "skill": "python_types",
            "kind": "knowledge",
            "difficulty": "EASY",
            "difficulty_rating": 1000,
            "prompt": "Câu hỏi",
            "options": [RIGHT, WRONG, "sai 2", "sai 3"],
            "correct_answer": RIGHT,
            "explanation": "Giải thích",
        }
        # ID tăng dần để cùng một hạt giống ngẫu nhiên luôn chọn cùng một câu.
        questions = [Question(id=UUID(int=next(ids)), **defaults | fields) for _ in range(count)]
        db.add_all(questions)
        db.commit()
        return questions

    return add
