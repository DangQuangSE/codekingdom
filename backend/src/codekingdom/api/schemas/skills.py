from pydantic import BaseModel, ConfigDict, Field

from codekingdom.core.skills.skills import Skill, Topic
from codekingdom.oracle.strength import Strength


class SkillOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    name: Skill
    topic: Topic
    is_unlocked: bool
    strength: Strength
    rating: int | None = Field(description="null nếu chưa trả lời câu nào")
    answered_count: int


class SkillMapOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    unlock_cost: int = Field(description="Điểm Tri Thức để mở thêm một kỹ năng")
    skills: list[SkillOut]
