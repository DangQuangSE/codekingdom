from generator.drafting.command import draft_all
from generator.drafting.drafts import Draft
from generator.drafting.ideas import Idea
from generator.sandbox.docker import RunResult
from generator.sandbox.enums import RunStatus
from generator.variants.templates import QuestionTemplate, read_templates

from codekingdom.core.skills.enums import Topic

EXAMPLE = QuestionTemplate(
    key="py-example",
    skill="python_types",
    difficulty="EASY",
    prompt="In ra gì?",
    code="print({{x}})",
    explanation="In {{x}}.",
    variants=[{"values": {"x": 1}}],
)


class OneIdeaModel:
    def ask(self, question, shape):
        if shape is not Draft:
            return shape(steps="", output="0")
        if "Hopeless" in question.text:
            raise ValueError("cắt giữa chừng")
        values = [{"a": number} for number in range(4)]
        return Draft(code="print({{a}})", explanation="In {{a}}.", variants=values)


class FixedSandbox:
    def run(self, code):
        return RunResult(RunStatus.OK, "1")


def test_a_refused_idea_does_not_stop_the_others(tmp_path, capsys):
    ideas = [
        Idea(key=key, skill="python_types", trap=trap, source="https://example.com")
        for key, trap in [("py-first", "Hopeless."), ("py-second", "Easy.")]
    ]
    draft_all(
        ideas, {Topic.PYTHON: EXAMPLE}, OneIdeaModel(), {Topic.PYTHON: FixedSandbox()}, tmp_path
    )
    assert [template.key for template in read_templates(tmp_path)] == ["py-second"]
    first, second = capsys.readouterr().out.splitlines()
    assert first.startswith("py-first: không viết được")
    assert second.startswith("py-second: 4 biến thể")
