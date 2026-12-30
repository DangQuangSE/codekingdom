import pytest
from generator.sandbox.docker import RunResult
from generator.sandbox.enums import RunStatus
from generator.variants.build import build_variants
from generator.variants.templates import QuestionTemplate

from codekingdom.core.skills.enums import Topic

TEMPLATE = {
    "key": "py-add",
    "skill": "python_types",
    "difficulty": "EASY",
    "prompt": "Đoạn code này in ra gì?",
    "code": "\nprint({{a}} + 1)\n",
    "explanation": "Cộng 1 vào {{a}}.",
    "variants": [{"values": {"a": 1}, "distractors": ["1", "11", "3"]}],
}


class FakeSandbox:
    def __init__(self, status=RunStatus.OK, output="2"):
        self.result = RunResult(status, output)

    def run(self, code):
        return self.result


def build(sandbox=None, **changes):
    template = QuestionTemplate.model_validate(TEMPLATE | changes)
    return build_variants([template], {Topic.PYTHON: sandbox or FakeSandbox()})


def test_the_answer_comes_from_the_sandbox():
    [record] = build(FakeSandbox(output="42")).records
    assert record.correct_answer == "42"
    assert (record.code, record.explanation) == ("print(1 + 1)", "Cộng 1 vào 1.")
    assert record.template_key == "py-add"
    assert sorted(record.options) == ["1", "11", "3", "42"]


def test_building_again_gives_the_same_question():
    assert build().records == build().records


def test_changed_code_makes_a_new_question():
    [before] = build().records
    [after] = build(code="print({{a}} + 2)").records
    assert before.question_id != after.question_id


@pytest.mark.parametrize("distractors", [[], ["1", "3"], ["1", "1", "3"]])
def test_too_few_distractors_makes_a_typed_question(distractors):
    [record] = build(variants=[{"values": {"a": 1}, "distractors": distractors}]).records
    assert record.options is None


@pytest.mark.parametrize("status", [status for status in RunStatus if status is not RunStatus.OK])
def test_a_failed_run_is_refused(status):
    report = build(FakeSandbox(status, ""))
    assert report.records == []
    assert len(report.problems) == 1


@pytest.mark.parametrize(
    "changes",
    [
        {"code": "print({{a}} + {{b}})"},
        {"explanation": "Cộng {{b}}."},
        {"variants": [{"values": {"a": 1, "b": 2}}]},
        {"variants": [{"values": {"a": 1}, "distractors": ["2", "3", "4"]}]},
    ],
)
def test_a_wrong_template_is_refused(changes):
    report = build(**changes)
    assert report.records == []
    assert len(report.problems) == 1


def test_no_output_is_refused():
    assert build(FakeSandbox(output="\n")).records == []


def test_repeated_variants_are_refused():
    report = build(variants=[{"values": {"a": 1}}, {"values": {"a": 1}}])
    assert len(report.records) == 1
    assert len(report.problems) == 1
