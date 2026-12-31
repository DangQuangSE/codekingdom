from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime

from sqlalchemy.orm import Session

from codekingdom.core.quiz.constants import KNOWLEDGE_POINTS, PATCH_GOLD, PATCH_KNOWLEDGE
from codekingdom.core.quiz.enums import AttemptContext, Difficulty, ReviewStatus
from codekingdom.core.quiz.rewards import gold_reward
from codekingdom.db.models import Attempt, Kingdom, Question
from codekingdom.services.battle.battles import BattleView, record_battle_answer
from codekingdom.services.kingdom.challenges import ChallengeView, record_answer
from codekingdom.services.kingdom.rewards import NO_REWARD, Reward, pay_reward
from codekingdom.services.quiz.reviews import ReviewResult, record_review
from codekingdom.services.skills.ratings import learn_from_answer


@dataclass(frozen=True)
class Answered:
    attempt: Attempt
    question: Question
    kingdom: Kingdom
    is_correct: bool
    now: datetime


@dataclass(frozen=True)
class Outcome:
    reward: Reward = NO_REWARD
    challenge: ChallengeView | None = None
    review: ReviewResult | None = None
    battle: BattleView | None = None


def settle_answer(db: Session, answered: Answered) -> Outcome:
    return SETTLE_BY_CONTEXT[AttemptContext(answered.attempt.context)](db, answered)


def _settle_learning(db: Session, answered: Answered) -> Outcome:
    review = _learn(db, answered)
    if not answered.is_correct:
        answered.kingdom.combo = 0
        return Outcome(review=review)
    answered.kingdom.combo += 1
    difficulty = Difficulty(answered.question.difficulty)
    gold = gold_reward(difficulty, answered.kingdom.combo)
    knowledge = KNOWLEDGE_POINTS[difficulty]
    if review is not None and review.status is ReviewStatus.PATCHED:
        gold += PATCH_GOLD
        knowledge += PATCH_KNOWLEDGE
    return Outcome(pay_reward(answered.kingdom, gold, knowledge, answered.now), review=review)


def _settle_challenge(db: Session, answered: Answered) -> Outcome:
    # Phần thưởng của thử thách là việc nâng cấp, nên không cộng vàng hay đổi combo.
    review = _learn(db, answered)
    challenge = record_answer(db, answered.attempt, answered.kingdom, answered.now)
    return Outcome(challenge=challenge, review=review)


def _settle_battle(db: Session, answered: Answered) -> Outcome:
    # Trận Boss đo cả tốc độ đọc, nên không đổi trình độ và không ghi vào Sổ Sửa Bug.
    difficulty = Difficulty(answered.question.difficulty)
    battle, reward = record_battle_answer(
        db, answered.attempt, difficulty, answered.kingdom, answered.now
    )
    return Outcome(reward, battle=battle)


def _learn(db: Session, answered: Answered) -> ReviewResult | None:
    attempt = answered.attempt
    learn_from_answer(db, attempt.user_id, answered.question, answered.is_correct)
    return record_review(db, attempt, answered.is_correct, answered.now)


SETTLE_BY_CONTEXT: dict[AttemptContext, Callable[[Session, Answered], Outcome]] = {
    AttemptContext.LEARN: _settle_learning,
    AttemptContext.REVIEW: _settle_learning,
    AttemptContext.CHALLENGE: _settle_challenge,
    AttemptContext.BOSS: _settle_battle,
}
