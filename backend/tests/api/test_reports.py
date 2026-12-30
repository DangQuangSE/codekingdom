import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from codekingdom.api.app import app
from codekingdom.db.models import QuestionReport

from .test_quiz import ask, reply

pytestmark = pytest.mark.db


def report(client, question, reason="Đáp án bị sai"):
    path = f"/api/attempts/{question['attempt_id']}/report"
    return client.post(path, json={"reason": reason})


def test_report_is_saved_with_the_question(player, add_questions, db, clock):
    [question] = add_questions()
    assert report(player, ask(player)).status_code == 204
    saved = db.scalars(select(QuestionReport)).one()
    assert (saved.question_id, saved.reason) == (question.id, "Đáp án bị sai")
    assert saved.reported_at == clock.now


def test_reporting_again_replaces_the_reason(player, add_questions, db):
    add_questions()
    question = ask(player)
    report(player, question)
    reply(player, question)
    assert report(player, question, "Đề bài thiếu dữ kiện").status_code == 204
    assert db.scalars(select(QuestionReport.reason)).all() == ["Đề bài thiếu dữ kiện"]


def test_cannot_report_a_question_never_asked(player, add_questions, db):
    add_questions()
    question = ask(player)
    with TestClient(app) as stranger:
        stranger.post("/api/session/guest")
        assert report(stranger, question).status_code == 404
    assert db.scalars(select(QuestionReport)).all() == []


def test_empty_reason_is_refused(player, add_questions):
    add_questions()
    assert report(player, ask(player), "").status_code == 422
