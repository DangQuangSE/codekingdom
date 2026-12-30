from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from sqlalchemy import Select, select
from sqlalchemy.orm import Session

from codekingdom.core.skills import TOPIC_OF, UNLOCK_COST, Skill, Topic
from codekingdom.db.models import UserSkill
from codekingdom.services.errors import GameError
from codekingdom.services.kingdoms import lock_kingdom


@dataclass(frozen=True)
class SkillView:
    name: Skill
    topic: Topic
    is_unlocked: bool


@dataclass(frozen=True)
class SkillMapView:
    unlock_cost: int
    skills: list[SkillView]


def unlocked_skills(user_id: UUID) -> Select[str]:
    """Câu truy vấn con, để nơi gọi lọc ngay trong database."""
    return select(UserSkill.skill).where(UserSkill.user_id == user_id)


def view_skills(db: Session, user_id: UUID) -> SkillMapView:
    unlocked = set(db.scalars(unlocked_skills(user_id)))
    return SkillMapView(
        unlock_cost=UNLOCK_COST,
        skills=[SkillView(skill, TOPIC_OF[skill], skill in unlocked) for skill in Skill],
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
