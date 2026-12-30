from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from sqlalchemy import Select, select
from sqlalchemy.orm import Session

from codekingdom.core.skills.skills import TOPIC_OF, UNLOCK_COST, Skill, Topic
from codekingdom.db.models import UserSkill
from codekingdom.oracle.strength import Strength, strength_of
from codekingdom.services.errors import GameError
from codekingdom.services.kingdom.kingdoms import lock_kingdom


@dataclass(frozen=True)
class SkillView:
    name: Skill
    topic: Topic
    is_unlocked: bool
    strength: Strength
    rating: int | None
    answered_count: int


@dataclass(frozen=True)
class SkillMapView:
    unlock_cost: int
    skills: list[SkillView]


def unlocked_skills(user_id: UUID) -> Select[str]:
    """Câu truy vấn con, để nơi gọi lọc ngay trong database."""
    return select(UserSkill.skill).where(UserSkill.user_id == user_id)


def view_skills(db: Session, user_id: UUID) -> SkillMapView:
    rows = db.scalars(select(UserSkill).where(UserSkill.user_id == user_id))
    unlocked = {Skill(row.skill): row for row in rows}
    return SkillMapView(
        unlock_cost=UNLOCK_COST,
        skills=[_to_view(skill, unlocked.get(skill)) for skill in Skill],
    )


def unlock_skill(db: Session, user_id: UUID, skill: Skill, now: datetime) -> SkillMapView:
    kingdom = lock_kingdom(db, user_id)
    if db.get(UserSkill, (user_id, skill)) is not None:
        raise GameError("SKILL_ALREADY_UNLOCKED", "Bạn đã mở kỹ năng này rồi.")
    if kingdom.knowledge_points < UNLOCK_COST:
        raise GameError("NOT_ENOUGH_KNOWLEDGE", "Không đủ Điểm Tri Thức để mở kỹ năng.")
    kingdom.knowledge_points -= UNLOCK_COST
    db.add(UserSkill(user_id=user_id, skill=skill, unlocked_at=now))
    db.flush()
    view = view_skills(db, user_id)
    db.commit()
    return view


def _to_view(skill: Skill, row: UserSkill | None) -> SkillView:
    rating = row.rating if row else None
    answered_count = row.answered_count if row else 0
    return SkillView(
        name=skill,
        topic=TOPIC_OF[skill],
        is_unlocked=row is not None,
        strength=strength_of(rating, answered_count),
        rating=None if rating is None else round(rating),
        answered_count=answered_count,
    )
