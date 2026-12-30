"""Chuỗi câu hỏi phải vượt qua để nâng Tòa Thị Chính."""

import random
from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from codekingdom.core.kingdom.buildings import (
    CHALLENGE_PASS,
    CHALLENGE_QUESTIONS,
    Building,
    passes_challenge,
    upgrade_cost,
)
from codekingdom.core.quiz.questions import AttemptContext
from codekingdom.db.models import Attempt, Challenge, Kingdom
from codekingdom.services.kingdom.kingdoms import (
    find_open_challenge,
    lock_kingdom,
    pay_and_level_up,
    require_gold,
    require_same_level,
)
from codekingdom.services.quiz.attempts import (
    QuestionView,
    ask,
    find_pending,
    load_candidates,
    new_attempt,
)


class ChallengeStatus(StrEnum):
    OPEN = "open"
    PASSED = "passed"
    FAILED = "failed"


@dataclass(frozen=True)
class ChallengeView:
    status: ChallengeStatus
    answered: int
    correct: int
    total: int = CHALLENGE_QUESTIONS
    pass_mark: int = CHALLENGE_PASS


@dataclass(frozen=True)
class ChallengeTurn:
    progress: ChallengeView
    question: QuestionView


def take_turn(
    db: Session, user_id: UUID, from_level: int, now: datetime, rng: random.Random
) -> ChallengeTurn:
    """Mở thử thách mới, hoặc đưa câu tiếp theo của thử thách đang dở."""
    kingdom = lock_kingdom(db, user_id)
    challenge = find_open_challenge(db, user_id) or _open(db, kingdom, from_level, now)
    question = find_pending(db, Attempt.challenge_id == challenge.id)
    if question is None:
        attempt = new_attempt(user_id, AttemptContext.CHALLENGE, now)
        attempt.challenge_id = challenge.id
        asked = db.scalars(
            select(Attempt.question_id).where(Attempt.challenge_id == challenge.id)
        ).all()
        question = ask(db, attempt, load_candidates(db, user_id, excluded=asked), rng)
    turn = ChallengeTurn(_progress(db, challenge), question)
    db.commit()
    return turn


def record_answer(
    db: Session, attempt: Attempt, kingdom: Kingdom, now: datetime
) -> ChallengeView | None:
    """Gọi sau khi đã chấm. Trả None nếu lượt này không thuộc thử thách nào."""
    if attempt.challenge_id is None:
        return None
    challenge = db.get_one(Challenge, attempt.challenge_id)
    db.flush()
    progress = _progress(db, challenge)
    if progress.answered < CHALLENGE_QUESTIONS:
        return progress

    challenge.finished_at = now
    challenge.is_passed = passes_challenge(progress.correct)
    if challenge.is_passed:
        # Luôn đủ vàng: đã kiểm tra lúc mở, và khi thử thách còn mở thì không tiêu vàng được.
        pay_and_level_up(kingdom, Building.TOWN_HALL, now)
    return _progress(db, challenge)


def _open(db: Session, kingdom: Kingdom, from_level: int, now: datetime) -> Challenge:
    level = kingdom.town_hall_level
    require_same_level(level, from_level)
    require_gold(kingdom, upgrade_cost(Building.TOWN_HALL, level), now)
    challenge = Challenge(user_id=kingdom.user_id, from_level=level, started_at=now)
    db.add(challenge)
    db.flush()
    return challenge


def _progress(db: Session, challenge: Challenge) -> ChallengeView:
    results = db.scalars(
        select(Attempt.is_correct).where(
            Attempt.challenge_id == challenge.id, Attempt.answered_at.is_not(None)
        )
    ).all()
    return ChallengeView(_status(challenge), answered=len(results), correct=results.count(True))


def _status(challenge: Challenge) -> ChallengeStatus:
    if challenge.is_passed is None:
        return ChallengeStatus.OPEN
    return ChallengeStatus.PASSED if challenge.is_passed else ChallengeStatus.FAILED
