from collections.abc import Sequence

from pydantic import BaseModel

from codekingdom.core.quiz.enums import Difficulty
from codekingdom.core.skills.constants import TOPIC_OF
from generator.drafting.constants import (
    ASKED_VARIANTS,
    DRAFT_ATTEMPTS,
    DRAFT_REQUEST,
    DRAFT_TEMPERATURE,
    MIN_VARIANTS,
    PROMPTS,
    RETRY_REQUEST,
    TOO_FEW_VARIANTS,
    TOPIC_RULES,
)
from generator.drafting.guessed import CheckedVariant, GuessedTemplate, add_guesses
from generator.drafting.ideas import Idea
from generator.llm.client import LanguageModel, Question
from generator.variants.build import Sandbox, build_variants
from generator.variants.templates import QuestionTemplate, Variant


class Draft(BaseModel):
    code: str
    explanation: str
    variants: list[dict[str, int | str]]


class DraftRefusedError(Exception):
    pass


def draft_template(
    idea: Idea, example: QuestionTemplate, model: LanguageModel, sandbox: Sandbox
) -> GuessedTemplate:
    problems: list[str] = []
    for seed in range(DRAFT_ATTEMPTS):
        request = _request(idea, example, problems)
        question = Question(request, seed, DRAFT_TEMPERATURE, can_think=True)
        try:
            template = _to_template(idea, model.ask(question, Draft))
        except ValueError as error:
            problems = [str(error)]
            continue
        checked, problems = _run_variants(template, sandbox)
        if len(checked) >= MIN_VARIANTS:
            return add_guesses(template, checked, model)
        problems.append(TOO_FEW_VARIANTS.format(count=len(checked)))
    raise DraftRefusedError("; ".join(problems))


def _request(idea: Idea, example: QuestionTemplate, problems: Sequence[str]) -> str:
    shown = Draft(
        code=example.code.strip("\n"),
        explanation=example.explanation,
        variants=[variant.values for variant in example.variants],
    )
    request = DRAFT_REQUEST.format(
        trap=idea.trap,
        topic_rules=TOPIC_RULES[TOPIC_OF[idea.skill]],
        variants=ASKED_VARIANTS,
        example=shown.model_dump_json(indent=1),
    )
    if not problems:
        return request
    return request + RETRY_REQUEST.format(problems="\n".join(problems))


def _to_template(idea: Idea, draft: Draft) -> QuestionTemplate:
    return QuestionTemplate(
        key=idea.key,
        skill=idea.skill,
        difficulty=Difficulty.EASY,
        prompt=PROMPTS[TOPIC_OF[idea.skill]],
        code=draft.code,
        explanation=draft.explanation,
        source=idea.source,
        variants=[Variant(values=values) for values in draft.variants],
    )


def _run_variants(
    template: QuestionTemplate, sandbox: Sandbox
) -> tuple[list[CheckedVariant], list[str]]:
    good: dict[str, CheckedVariant] = {}
    problems: list[str] = []
    for variant in template.variants:
        # Chạy riêng từng biến thể để biết kết quả nào thuộc về nó.
        alone = template.model_copy(update={"variants": [variant]})
        report = build_variants([alone], {TOPIC_OF[template.skill]: sandbox})
        problems += report.problems
        for record in report.records:
            checked = CheckedVariant(variant, record.code or "", record.correct_answer)
            good.setdefault(record.key, checked)
    return list(good.values()), problems
