from uuid import UUID

from pydantic import BaseModel, ConfigDict

from codekingdom.core.battle.enums import BattleStatus
from codekingdom.core.skills.enums import Skill


class SkillScoreOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    skill: Skill
    correct: int
    total: int


class BattleOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    status: BattleStatus
    boss_health: int
    boss_max_health: int
    castle_health: int
    castle_max_health: int
    seconds_to_next_hit: int
    scores: list[SkillScoreOut]
    skill_to_review: Skill | None
