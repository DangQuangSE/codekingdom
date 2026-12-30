import tomllib
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field

from codekingdom.core.quiz.enums import Difficulty
from codekingdom.core.skills.enums import Skill
from codekingdom.services.content.constants import KEY_PATTERN
from generator.variants.constants import INVALID_FILE, MAX_TEMPLATE_KEY_LENGTH, TEMPLATE_PATTERN


class Variant(BaseModel):
    model_config = ConfigDict(extra="forbid")

    values: dict[str, str | int] = Field(min_length=1)
    distractors: list[str] = []


class QuestionTemplate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    key: str = Field(pattern=KEY_PATTERN, max_length=MAX_TEMPLATE_KEY_LENGTH)
    skill: Skill
    difficulty: Difficulty
    prompt: str = Field(min_length=1)
    code: str = Field(min_length=1)
    explanation: str = Field(min_length=1)
    source: str | None = None
    variants: list[Variant] = Field(min_length=1)


def read_templates(folder: Path) -> list[QuestionTemplate]:
    return [_read(path) for path in sorted(folder.glob(TEMPLATE_PATTERN))]


def _read(path: Path) -> QuestionTemplate:
    try:
        return QuestionTemplate.model_validate(tomllib.loads(path.read_text(encoding="utf-8")))
    except ValueError as error:
        raise ValueError(INVALID_FILE.format(path=path, reason=error)) from error
