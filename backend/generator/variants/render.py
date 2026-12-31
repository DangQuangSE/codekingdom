import hashlib
from dataclasses import dataclass

from generator.variants.constants import (
    KEY_HASH_LENGTH,
    PLACEHOLDER,
    UNKNOWN_VALUES,
    UNUSED_VALUES,
)
from generator.variants.templates import QuestionTemplate, Variant


@dataclass(frozen=True)
class RenderedVariant:
    key: str
    code: str
    explanation: str


def render(template: QuestionTemplate, variant: Variant) -> RenderedVariant:
    in_code = set(PLACEHOLDER.findall(template.code))
    needed = in_code | set(PLACEHOLDER.findall(template.explanation))
    if missing := needed - variant.values.keys():
        raise ValueError(UNKNOWN_VALUES.format(names=", ".join(sorted(missing))))
    if unused := variant.values.keys() - in_code:
        raise ValueError(UNUSED_VALUES.format(names=", ".join(sorted(unused))))
    code = _fill(template.code, variant).strip("\n")
    # Key đổi theo code, nên câu đã sửa được tính là câu mới và không giữ điểm độ khó cũ.
    code_hash = hashlib.sha256(code.encode()).hexdigest()[:KEY_HASH_LENGTH]
    return RenderedVariant(
        f"{template.key}-{code_hash}", code, _fill(template.explanation, variant).strip()
    )


def _fill(text: str, variant: Variant) -> str:
    return PLACEHOLDER.sub(lambda match: str(variant.values[match[1]]), text)
