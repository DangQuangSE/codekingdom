import pytest
from sqlalchemy import select

from codekingdom.db.models import Question
from codekingdom.services.content.question_bank import SyncResult, sync_questions
from codekingdom.services.content.question_records import QuestionRecord

pytestmark = pytest.mark.db


def record(key="py-example", **change):
    fields = {
        "key": key,
        "skill": "python_types",
        "kind": "output",
        "difficulty": "EASY",
        "prompt": "In ra gì?",
        "code": "print(1)",
        "correct_answer": "1",
        "explanation": "In ra số 1.",
    }
    return QuestionRecord.model_validate(fields | change)


def test_loading_twice_adds_no_duplicates(db):
    assert sync_questions(db, [record()]) == SyncResult(added=1, updated=0, retired=0)
    assert sync_questions(db, [record()]) == SyncResult(added=0, updated=1, retired=0)
    assert len(db.scalars(select(Question)).all()) == 1


def test_editing_a_question_keeps_its_learned_difficulty(db):
    sync_questions(db, [record()])
    question = db.scalars(select(Question)).one()
    assert question.difficulty_rating == 1000
    question.difficulty_rating = 1111
    db.commit()

    sync_questions(db, [record(prompt="Đề đã sửa")])
    assert (question.prompt, question.difficulty_rating) == ("Đề đã sửa", 1111)

    sync_questions(db, [record(difficulty="HARD")])
    assert question.difficulty_rating == 1400


def test_removed_question_is_retired_and_can_come_back(db):
    sync_questions(db, [record("first"), record("second")])
    assert sync_questions(db, [record("first")]).retired == 1
    assert sync_questions(db, [record("first")]).retired == 0
    assert sorted(db.scalars(select(Question.is_active))) == [False, True]

    sync_questions(db, [record("first"), record("second")])
    assert set(db.scalars(select(Question.is_active))) == {True}
