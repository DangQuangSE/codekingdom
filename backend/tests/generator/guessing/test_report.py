import pytest
from generator.guessing.report import score_groups

from codekingdom.services.content.question_records import QuestionRecord


def record(skill, difficulty):
    return QuestionRecord(
        key="a",
        skill=skill,
        kind="output",
        difficulty=difficulty,
        prompt="In ra gì?",
        code="1",
        correct_answer="1",
        explanation="Số 1.",
    )


def test_scores_are_averaged_by_topic_difficulty_and_in_total():
    scores = [
        (record("python_types", "EASY"), 1.0),
        (record("python_classes", "HARD"), 0.0),
        (record("sql_join", "EASY"), 0.5),
    ]
    groups = {group.name: (group.questions, group.right_share) for group in score_groups(scores)}
    assert groups == {
        "python": (2, 0.5),
        "sql": (1, 0.5),
        "EASY": (2, 0.75),
        "HARD": (1, 0.0),
        "Tất cả": (3, pytest.approx(0.5)),
    }
