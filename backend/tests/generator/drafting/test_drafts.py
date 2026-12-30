import pytest
from generator.drafting.drafts import Draft, DraftRefusedError, draft_template
from generator.drafting.ideas import Idea
from generator.sandbox.docker import RunResult
from generator.sandbox.enums import RunStatus
from generator.variants.templates import QuestionTemplate

IDEA = Idea(key="py-add", skill="python_types", trap="Addition.", source="https://example.com")
EXAMPLE = QuestionTemplate(
    key="py-example",
    skill="python_types",
    difficulty="EASY",
    prompt="In ra gì?",
    code="print({{x}})",
    explanation="In {{x}}.",
    variants=[{"values": {"x": 1}}],
)
GOOD = Draft(
    code="print({{a}} + 1)", explanation="Cộng 1.", variants=[{"a": number} for number in range(4)]
)


class FakeModel:
    def __init__(self, drafts, guesses=("wrong",)):
        self.drafts = list(drafts)
        self.guesses = guesses
        self.requests = []

    def ask(self, question, shape):
        if shape is not Draft:
            return shape(steps="", output=self.guesses[question.seed % len(self.guesses)])
        self.requests.append(question.text)
        draft = self.drafts.pop(0) if self.drafts else None
        if draft is None:
            raise ValueError("cắt giữa chừng")
        return draft


class AddingSandbox:
    def run(self, code):
        if "bad" in code:
            return RunResult(RunStatus.FAILED)
        return RunResult(RunStatus.OK, str(int(code[len("print(") :].split(" ")[0]) + 1))


def draft(model):
    return draft_template(IDEA, EXAMPLE, model, AddingSandbox())


def test_a_good_draft_becomes_a_template():
    drafted = draft(FakeModel([GOOD], guesses=("7", "8", "9")))
    template = drafted.template
    assert (template.key, template.skill, template.source) == ("py-add", IDEA.skill, IDEA.source)
    assert [variant.values["a"] for variant in template.variants] == [0, 1, 2, 3]
    assert all(set(variant.distractors) == {"7", "8", "9"} for variant in template.variants)
    assert template.difficulty == "HARD"
    assert drafted.right_share == 0


def test_only_wrong_guesses_become_distractors():
    first = draft(FakeModel([GOOD], guesses=("1", "7"))).template.variants[0]
    assert first.distractors == ["7"]


def test_a_broken_variant_is_left_out():
    variants = [*GOOD.variants, {"a": "bad"}]
    template = draft(FakeModel([GOOD.model_copy(update={"variants": variants})])).template
    assert len(template.variants) == 4


@pytest.mark.parametrize(
    ("refused", "reason"),
    [
        (None, "cắt giữa chừng"),
        (GOOD.model_copy(update={"variants": GOOD.variants[:3]}), "chỉ có 3 biến thể"),
        (GOOD.model_copy(update={"code": "print({{a}} + {{b}})"}), "thiếu giá trị cho b"),
        (GOOD.model_copy(update={"code": ""}), "at least 1 character"),
    ],
)
def test_the_next_attempt_is_told_what_was_wrong(refused, reason):
    model = FakeModel([refused, GOOD])
    assert draft(model).template.key == "py-add"
    first, second = model.requests
    assert reason not in first
    assert reason in second


def test_it_gives_up_after_a_few_attempts():
    with pytest.raises(DraftRefusedError, match="cắt giữa chừng"):
        draft(FakeModel([]))
