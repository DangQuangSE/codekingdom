import json
from collections import Counter
from pathlib import Path

import pytest

from codekingdom.core.skills.enums import Skill
from codekingdom.services.content.constants import MAX_CODE_LINE_LENGTH
from codekingdom.services.content.question_bank import read_content
from codekingdom.services.content.question_records import InvalidQuestionsError, parse_questions

CONTENT = Path(__file__).parents[2] / "content" / "questions"

VALID = {
    "key": "py-example",
    "skill": "python_types",
    "kind": "output",
    "difficulty": "EASY",
    "prompt": "Đoạn code này in ra gì?",
    "code": "print(1)",
    "options": ["1", "2", "3", "4"],
    "correct_answer": "1",
    "explanation": "In ra số 1.",
}


def parse(*questions):
    content = "\n".join(json.dumps(question) for question in questions)
    return parse_questions({"test.jsonl": content})


def test_committed_questions_are_valid_and_cover_every_skill():
    per_skill = Counter(record.skill for record in parse_questions(read_content(CONTENT)))
    assert set(per_skill) == set(Skill)
    assert min(per_skill.values()) >= 6


def test_question_id_depends_only_on_the_key():
    before, after = parse(VALID)[0], parse(VALID | {"prompt": "Đề đã sửa"})[0]
    assert before.question_id == after.question_id


def test_typed_output_question_needs_no_options():
    assert parse(VALID | {"options": None})[0].options is None


@pytest.mark.parametrize(
    "change",
    [
        {"key": "Có Dấu"},
        {"skill": "cooking"},
        {"difficulty": "easy"},
        {"code": None},
        {"options": ["1", "2", "3"]},
        {"options": ["1", "2", "3", "3"]},
        {"correct_answer": "9"},
        {"kind": "knowledge", "options": None},
        {"anwser": "gõ nhầm tên trường"},
    ],
)
def test_invalid_question_is_refused(change):
    with pytest.raises(InvalidQuestionsError):
        parse(VALID | change)


def test_code_must_fit_a_phone():
    widest = "x" * MAX_CODE_LINE_LENGTH
    assert parse(VALID | {"code": f"{widest}\n{widest}"})
    with pytest.raises(InvalidQuestionsError, match="vừa điện thoại"):
        parse(VALID | {"code": f"{widest}\n{widest}x"})


def test_every_problem_is_reported_with_its_line():
    with pytest.raises(InvalidQuestionsError) as caught:
        parse(VALID, VALID | {"key": "other", "correct_answer": "9"}, VALID)
    assert [problem.rsplit(": ", 1)[0].split(": ")[0] for problem in caught.value.problems] == [
        "test.jsonl:2",
        "test.jsonl:3",
    ]
