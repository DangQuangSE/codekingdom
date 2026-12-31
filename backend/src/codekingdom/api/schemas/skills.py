from pydantic import BaseModel, ConfigDict

from codekingdom.core.skills.enums import Skill, Topic
from codekingdom.oracle.enums import Strength


class SkillOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    name: Skill
    topic: Topic
    is_unlocked: bool
    strength: Strength
    rating: int | None
    answered_count: int


class SkillMapOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    unlock_cost: int
    skills: list[SkillOut]
