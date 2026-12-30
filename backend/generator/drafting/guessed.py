from collections.abc import Sequence
from dataclasses import dataclass

from codekingdom.core.skills.constants import TOPIC_OF
from generator.guessing.guesses import guess_output, pick_distractors, suggest_difficulty
from generator.llm.client import LanguageModel
from generator.variants.constants import DISTRACTOR_COUNT
from generator.variants.templates import QuestionTemplate, Variant


@dataclass(frozen=True)
class CheckedVariant:
    variant: Variant
    code: str
    answer: str


@dataclass(frozen=True)
class GuessedTemplate:
    template: QuestionTemplate
    right_share: float


def add_guesses(
    template: QuestionTemplate, checked: Sequence[CheckedVariant], model: LanguageModel
) -> GuessedTemplate:
    results = [
        guess_output(model, TOPIC_OF[template.skill], run.code, run.answer) for run in checked
    ]
    variants = [
        run.variant.model_copy(
            update={"distractors": pick_distractors(result.wrong, run.answer, DISTRACTOR_COUNT)}
        )
        for run, result in zip(checked, results, strict=True)
    ]
    right_share = sum(result.right_share for result in results) / len(results)
    changes = {"variants": variants, "difficulty": suggest_difficulty(1 - right_share)}
    return GuessedTemplate(template.model_copy(update=changes), right_share)
