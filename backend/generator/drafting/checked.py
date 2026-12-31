from dataclasses import dataclass

from codekingdom.core.skills.constants import TOPIC_OF
from generator.variants.build import Sandbox, build_variants
from generator.variants.templates import QuestionTemplate, Variant


@dataclass(frozen=True)
class CheckedVariant:
    variant: Variant
    code: str
    answer: str


@dataclass(frozen=True)
class CheckReport:
    good: list[CheckedVariant]
    problems: list[str]


def check_variants(template: QuestionTemplate, sandbox: Sandbox) -> CheckReport:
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
    return CheckReport(list(good.values()), problems)
