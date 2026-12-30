import pytest
from generator.knowledge.candidates import Candidate, read_candidates, write_candidates
from generator.knowledge.publish_command import find_unfinished, publish

from codekingdom.services.content.question_bank import read_content
from codekingdom.services.content.question_records import QuestionRecord, parse_questions


def review(key, skill, decision, reason=""):
    question = QuestionRecord(
        key=key,
        skill=skill,
        kind="knowledge",
        difficulty="EASY",
        prompt='"NULL" là gì?',
        options=["Không có giá trị", "Số 0", "Chuỗi ''", "\\N"],
        correct_answer="Không có giá trị",
        explanation="NULL.",
        source="https://example.com",
    )
    return Candidate(
        question=question, topic="null", evidence="NULL.", decision=decision, reason=reason
    )


def test_a_review_file_reads_back_the_same(tmp_path):
    reviews = [
        review("sql-doc-a", "sql_null", "undecided"),
        review("sql-doc-b", "sql_null", "drop", "sai"),
    ]
    path = tmp_path / "reviews" / "knowledge.toml"
    write_candidates(reviews, path)
    assert read_candidates(path) == reviews


def test_only_kept_questions_reach_the_game(tmp_path):
    reviews = [
        review("sql-doc-a", "sql_null", "keep"),
        review("sql-doc-b", "sql_null", "drop", "sai"),
        review("py-doc-a", "python_types", "keep"),
    ]
    assert publish(reviews, tmp_path) == 2
    published = parse_questions(read_content(tmp_path))
    assert {question.key for question in published} == {"sql-doc-a", "py-doc-a"}


@pytest.mark.parametrize(
    ("decision", "reason", "is_finished"),
    [("undecided", "", False), ("drop", "", False), ("drop", "sai", True), ("keep", "", True)],
)
def test_every_question_needs_a_decision(decision, reason, is_finished):
    problems = find_unfinished([review("sql-doc-a", "sql_null", decision, reason)])
    assert (problems == []) is is_finished
