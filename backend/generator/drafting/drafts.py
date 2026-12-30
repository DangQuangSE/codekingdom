from collections.abc import Sequence

from pydantic import BaseModel

from codekingdom.core.quiz.enums import Difficulty
from codekingdom.core.skills.constants import TOPIC_OF
from codekingdom.services.content.constants import MAX_CODE_LINE_LENGTH
from generator.drafting.checked import check_variants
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
from generator.drafting.ideas import Idea
from generator.llm.client import LanguageModel, Question
from generator.variants.build import Sandbox
from generator.variants.templates import QuestionTemplate, Variant


class Draft(BaseModel):
    code: str
    explanation: str
    variants: list[dict[str, int | str]]


class DraftRefusedError(Exception):
    pass


def draft_template(
    idea: Idea, example: QuestionTemplate, model: LanguageModel, sandbox: Sandbox
) -> QuestionTemplate:
    problems: list[str] = []
    for seed in range(DRAFT_ATTEMPTS):
        request = _request(idea, example, problems)
        question = Question(request, seed, DRAFT_TEMPERATURE, can_think=True)
        try:
            template = _to_template(idea, model.ask(question, Draft))
        except ValueError as error:
            problems = [str(error)]
            continue
        report = check_variants(template, sandbox)
        if len(report.good) >= MIN_VARIANTS:
            return template.model_copy(update={"variants": [run.variant for run in report.good]})
        problems = [*report.problems, TOO_FEW_VARIANTS.format(count=len(report.good))]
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
        line_length=MAX_CODE_LINE_LENGTH,
        example=shown.model_dump_json(indent=1),
    )
    if not problems:
        return request
    return request + RETRY_REQUEST.format(problems="\n".join(problems))


def _to_template(idea: Idea, draft: Draft) -> QuestionTemplate:
    return QuestionTemplate(
        key=idea.key,
        skill=idea.skill,
        # Tạm thời. Bước đoán output sẽ gợi ý lại độ khó.
        difficulty=Difficulty.EASY,
        prompt=PROMPTS[TOPIC_OF[idea.skill]],
        code=draft.code,
        explanation=draft.explanation,
        source=idea.source,
        variants=[Variant(values=values) for values in draft.variants],
    )
