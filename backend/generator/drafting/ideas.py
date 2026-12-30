import tomllib
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field

from codekingdom.core.skills.enums import Skill
from codekingdom.services.content.constants import KEY_PATTERN
from generator.variants.constants import MAX_TEMPLATE_KEY_LENGTH


class Idea(BaseModel):
    model_config = ConfigDict(extra="forbid")

    key: str = Field(pattern=KEY_PATTERN, max_length=MAX_TEMPLATE_KEY_LENGTH)
    skill: Skill
    trap: str = Field(min_length=1)
    source: str


class _IdeaFile(BaseModel):
    ideas: list[Idea]


def read_ideas(path: Path) -> list[Idea]:
    return _IdeaFile.model_validate(tomllib.loads(path.read_text(encoding="utf-8"))).ideas
