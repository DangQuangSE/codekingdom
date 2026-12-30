import tomllib
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field

from codekingdom.core.skills.enums import Skill


class SkillTopics(BaseModel):
    model_config = ConfigDict(extra="forbid")

    skill: Skill
    topics: list[str] = Field(min_length=1)


class _TopicFile(BaseModel):
    skills: list[SkillTopics]


def read_topics(path: Path) -> list[SkillTopics]:
    return _TopicFile.model_validate(tomllib.loads(path.read_text(encoding="utf-8"))).skills
