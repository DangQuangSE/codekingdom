from pydantic import BaseModel, ConfigDict, Field

from codekingdom.core.kingdom.buildings import Building


class BuildingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    name: Building
    level: int
    upgrade_cost: int
    level_capped: bool


class KingdomOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    gold: int
    gold_rate_per_hour: int
    gold_capacity: int
    knowledge_points: int
    combo: int
    has_open_challenge: bool
    buildings: list[BuildingOut]


class UpgradeIn(BaseModel):
    from_level: int = Field(ge=1)
