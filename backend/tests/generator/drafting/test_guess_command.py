from generator.drafting.guess_command import guess_all
from generator.sandbox.docker import RunResult
from generator.sandbox.enums import RunStatus
from generator.variants.templates import QuestionTemplate, read_templates

from codekingdom.core.skills.enums import Topic


def template(key, code):
    return QuestionTemplate(
        key=key,
        skill="python_types",
        difficulty="EASY",
        prompt="In ra gì?",
        code=code,
        explanation="Số.",
        variants=[{"values": {"a": a}, "distractors": ["cũ"]} for a in (1, 2)],
    )


class GuessingModel:
    def __init__(self, *outputs):
        self.outputs = outputs

    def ask(self, question, shape):
        return shape(steps="", output=self.outputs[question.seed % len(self.outputs)])


class EchoSandbox:
    def run(self, code):
        if "broken" in code:
            return RunResult(RunStatus.FAILED)
        return RunResult(RunStatus.OK, code.removeprefix("print(").removesuffix(")"))


def guess(drafts, model, folder):
    return guess_all(drafts, model, {Topic.PYTHON: EchoSandbox()}, folder)


def test_wrong_guesses_replace_the_old_distractors(tmp_path):
    assert guess([template("py-a", "print({{a}})")], GuessingModel("1", "7"), tmp_path) == []
    [read] = read_templates(tmp_path)
    assert [set(variant.distractors) for variant in read.variants] == [{"7"}, {"1", "7"}]
    # Biến thể 1 đúng một nửa, biến thể 2 sai hết: trung bình sai 75%.
    assert read.difficulty == "HARD"


def test_a_broken_draft_is_reported_and_left_alone(tmp_path):
    drafts = [template("py-a", "broken {{a}}"), template("py-b", "print({{a}})")]
    problems = guess(drafts, GuessingModel("1"), tmp_path)
    assert len(problems) == 2
    assert all(problem.startswith("py-a") for problem in problems)
    assert [read.key for read in read_templates(tmp_path)] == ["py-b"]
