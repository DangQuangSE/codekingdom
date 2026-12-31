import random
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from codekingdom.core.battle.constants import (
    BOSS_HEALTH,
    CASTLE_HEALTH,
    VICTORY_GOLD,
    VICTORY_KNOWLEDGE,
)
from codekingdom.core.battle.enums import BattleStatus
from codekingdom.core.battle.fight import castle_health, seconds_to_next_hit, strike_boss
from codekingdom.core.battle.scores import SkillScore, skill_to_review
from codekingdom.core.quiz.enums import AttemptContext, Difficulty
from codekingdom.core.skills.enums import Skill
from codekingdom.db.models import Attempt, Battle, Kingdom, Question
from codekingdom.services.battle.constants import BATTLE_NOT_FOUND, BATTLE_OVER
from codekingdom.services.errors import GameError
from codekingdom.services.kingdom.kingdoms import lock_kingdom
from codekingdom.services.kingdom.rewards import NO_REWARD, Reward, pay_reward
from codekingdom.services.quiz.attempts import (
    QuestionView,
    ask_boss,
    find_pending,
    load_candidates,
    new_attempt,
)
from codekingdom.services.quiz.constants import MAX_CANDIDATES


@dataclass(frozen=True)
class BattleView:
    id: UUID
    status: BattleStatus
    boss_health: int
    boss_max_health: int
    castle_health: int
    castle_max_health: int
    seconds_to_next_hit: int
    scores: list[SkillScore]
    skill_to_review: Skill | None


def start_battle(db: Session, user_id: UUID, now: datetime) -> BattleView:
    lock_kingdom(db, user_id)
    battle = db.scalar(
        select(Battle).where(Battle.user_id == user_id, Battle.finished_at.is_(None))
    )
    if battle and _status(battle, now) is BattleStatus.LOST:
        battle.finished_at = now
        battle.is_won = False
        # Ghi trước khi mở trận mới, vì mỗi người chỉ được có một trận đang mở.
        db.flush()
        battle = None
    if battle is None:
        battle = Battle(user_id=user_id, started_at=now, boss_health=BOSS_HEALTH)
        db.add(battle)
        db.flush()
    view = _to_view(db, battle, now)
    db.commit()
    return view


def view_battle(db: Session, user_id: UUID, battle_id: UUID, now: datetime) -> BattleView:
    return _to_view(db, _find(db, user_id, battle_id), now)


def next_question(
    db: Session, user_id: UUID, battle_id: UUID, now: datetime, rng: random.Random
) -> QuestionView:
    lock_kingdom(db, user_id)
    battle = _find(db, user_id, battle_id)
    if _status(battle, now) is not BattleStatus.OPEN:
        raise GameError(*BATTLE_OVER)
    question = find_pending(db, Attempt.battle_id == battle_id)
    if question is None:
        attempt = new_attempt(user_id, AttemptContext.BOSS, now)
        attempt.battle_id = battle_id
        asked = db.scalars(
            select(Attempt.question_id)
            .where(Attempt.battle_id == battle_id)
            .order_by(Attempt.asked_at.desc())
            .limit(MAX_CANDIDATES)
        ).all()
        question = ask_boss(db, attempt, load_candidates(db, user_id, excluded=asked), rng)
    db.commit()
    return question


def record_battle_answer(
    db: Session, attempt: Attempt, difficulty: Difficulty, kingdom: Kingdom, now: datetime
) -> tuple[BattleView, Reward]:
    battle = db.get_one(Battle, attempt.battle_id)
    reward = NO_REWARD
    # Trả lời khi thành trì đã sập thì không còn gây sát thương.
    if attempt.is_correct and _status(battle, now) is BattleStatus.OPEN:
        battle.boss_health = strike_boss(battle.boss_health, difficulty)
        if battle.boss_health == 0:
            battle.finished_at = now
            battle.is_won = True
            reward = pay_reward(kingdom, VICTORY_GOLD, VICTORY_KNOWLEDGE, now)
    db.flush()
    return _to_view(db, battle, now), reward


def _find(db: Session, user_id: UUID, battle_id: UUID) -> Battle:
    battle = db.scalar(select(Battle).where(Battle.id == battle_id, Battle.user_id == user_id))
    if battle is None:
        raise GameError(*BATTLE_NOT_FOUND)
    return battle


def _status(battle: Battle, now: datetime) -> BattleStatus:
    if battle.is_won:
        return BattleStatus.WON
    return BattleStatus.OPEN if _castle_health(battle, now) > 0 else BattleStatus.LOST


def _castle_health(battle: Battle, now: datetime) -> int:
    return castle_health(battle.started_at, battle.finished_at or now)


def _to_view(db: Session, battle: Battle, now: datetime) -> BattleView:
    scores = _scores(db, battle.id)
    return BattleView(
        id=battle.id,
        status=_status(battle, now),
        boss_health=battle.boss_health,
        boss_max_health=BOSS_HEALTH,
        castle_health=_castle_health(battle, now),
        castle_max_health=CASTLE_HEALTH,
        seconds_to_next_hit=seconds_to_next_hit(battle.started_at, now),
        scores=scores,
        skill_to_review=skill_to_review(scores),
    )


def _scores(db: Session, battle_id: UUID) -> list[SkillScore]:
    rows = db.execute(
        select(Question.skill, func.count().filter(Attempt.is_correct.is_(True)), func.count())
        .join(Attempt, Attempt.question_id == Question.id)
        .where(Attempt.battle_id == battle_id, Attempt.answered_at.is_not(None))
        .group_by(Question.skill)
        .order_by(Question.skill)
    )
    return [SkillScore(Skill(skill), correct, total) for skill, correct, total in rows]
