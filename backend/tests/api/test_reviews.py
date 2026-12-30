import pytest
from sqlalchemy import select

from codekingdom.db.models import Attempt

from .conftest import RIGHT, WRONG
from .test_challenges import take_turn
from .test_quiz import ask, play, reply

pytestmark = pytest.mark.db


def notebook(client):
    return client.get("/api/reviews").json()


@pytest.fixture
def player_with_bug(player, add_questions):
    add_questions(20)
    [result] = play(player, WRONG)
    assert result["review"]["status"] == "opened"
    return player


def test_wrong_answer_goes_into_the_notebook(player_with_bug, clock):
    book = notebook(player_with_bug)
    assert (book["due_count"], book["open_count"], book["reviews_to_patch"]) == (0, 1, 3)
    [review] = book["reviews"]
    assert (review["passed"], review["is_due"], review["prompt"]) == (0, False, "Câu hỏi")

    clock.advance(days=1)
    assert notebook(player_with_bug)["due_count"] == 1


def test_right_answer_leaves_the_notebook_empty(player, add_questions):
    add_questions()
    assert play(player, RIGHT)[0]["review"] is None
    assert notebook(player)["reviews"] == []


def test_due_review_comes_before_new_questions(player_with_bug, clock, db):
    assert ask(player_with_bug)["context"] == "learn"
    play(player_with_bug, RIGHT)
    clock.advance(days=1)
    assert ask(player_with_bug)["context"] == "review"
    attempt = db.scalars(select(Attempt).where(Attempt.context == "review")).one()
    assert attempt.is_random is False
    assert attempt.predicted_p is not None


def test_three_right_reviews_patch_the_bug_and_pay_once(player_with_bug, clock):
    statuses, gold = [], []
    for days in (1, 3, 7):
        clock.advance(days=days)
        # Kho Báu đầy sau một ngày, nên tính cả phần bị mất để thấy đủ tiền thưởng.
        [result] = play(player_with_bug, RIGHT)
        statuses.append(result["review"]["status"])
        gold.append(result["gold_earned"] + result["gold_lost"])
        knowledge = result["knowledge_earned"]
    assert statuses == ["advanced", "advanced", "patched"]
    # Câu EASY: 10, 10, rồi 10 x 2 combo + 35 thưởng vá bug.
    assert gold == [10, 10, 55]
    assert knowledge == 1 + 3
    assert notebook(player_with_bug)["open_count"] == 0

    clock.advance(days=10)
    assert ask(player_with_bug)["context"] == "learn"


def test_wrong_review_starts_again_without_a_second_bug(player_with_bug, clock):
    clock.advance(days=1)
    play(player_with_bug, RIGHT)
    clock.advance(days=3)
    [result] = play(player_with_bug, WRONG)
    assert result["review"]["status"] == "restarted"
    [review] = notebook(player_with_bug)["reviews"]
    assert review["passed"] == 0


def test_same_question_wrong_twice_is_one_bug(player, add_questions):
    add_questions()
    play(player, WRONG, WRONG)
    assert notebook(player)["open_count"] == 1


def test_mistakes_in_a_challenge_are_reviewed_too(player, add_questions, clock):
    add_questions(5)
    clock.advance(hours=3)
    reply(player, take_turn(player).json()["question"], WRONG)
    assert notebook(player)["open_count"] == 1
