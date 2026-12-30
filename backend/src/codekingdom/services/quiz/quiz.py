"""Vòng chơi ở Học Viện: nhận câu hỏi, trả lời, nhận thưởng."""

import random
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from codekingdom.core.kingdom.buildings import gold_capacity
from codekingdom.core.kingdom.gold import deposit
from codekingdom.core.quiz.questions import AttemptContext, is_answer_correct
from codekingdom.core.quiz.rewards import (
    KNOWLEDGE_POINTS,
    PATCH_GOLD,
    PATCH_KNOWLEDGE,
    Difficulty,
    gold_reward,
)
from codekingdom.db.models import Attempt, Kingdom, Question
from codekingdom.services.errors import GameError
from codekingdom.services.kingdom.challenges import ChallengeView, record_answer
from codekingdom.services.kingdom.kingdoms import lock_kingdom, save_gold, settled_gold
from codekingdom.services.quiz.attempts import (
    QuestionView,
    ask,
    ask_review,
    find_pending,
    load_candidates,
    new_attempt,
)
from codekingdom.services.quiz.reviews import (
    ReviewResult,
    ReviewStatus,
    find_due_review,
    record_review,
)
from codekingdom.services.skills.ratings import learn_from_answer

ACADEMY_CONTEXTS = (AttemptContext.LEARN, AttemptContext.REVIEW)


@dataclass(frozen=True)
class Reward:
    gold_earned: int = 0
    gold_lost: int = 0
    knowledge_earned: int = 0


@dataclass(frozen=True)
class AnswerView:
    is_correct: bool
    correct_answer: str
    explanation: str
    gold_earned: int
    gold_lost: int
    knowledge_earned: int
    combo: int
    challenge: ChallengeView | None
    review: ReviewResult | None


def next_question(db: Session, user_id: UUID, now: datetime, rng: random.Random) -> QuestionView:
    """Trả lại câu đang dở, để không đổi câu liên tục nhằm né câu khó mà vẫn giữ combo."""
    # Khóa thành trì để bấm đúp không tạo hai lượt hỏi.
    lock_kingdom(db, user_id)
    view = find_pending(db, Attempt.user_id == user_id, Attempt.context.in_(ACADEMY_CONTEXTS))
    if view is None:
        view = _ask_due_review(db, user_id, now) or ask(
            db,
            new_attempt(user_id, AttemptContext.LEARN, now),
            load_candidates(db, user_id),
            rng,
        )
    db.commit()
    return view


def answer_question(
    db: Session, user_id: UUID, attempt_id: UUID, answer: str, now: datetime
) -> AnswerView:
    attempt = _lock_attempt(db, user_id, attempt_id)
    question = db.get_one(Question, attempt.question_id)
    kingdom = lock_kingdom(db, user_id)

    is_correct = is_answer_correct(answer, question.correct_answer, question.options is not None)
    attempt.answer = answer
    attempt.answered_at = now
    attempt.is_correct = is_correct
    learn_from_answer(db, user_id, question, is_correct)

    # Trong thử thách, phần thưởng là việc nâng cấp, nên không cộng vàng hay đổi combo.
    challenge = record_answer(db, attempt, kingdom, now)
    review = record_review(db, attempt, is_correct, now)
    is_patched = review is not None and review.status is ReviewStatus.PATCHED
    reward = Reward()
    if challenge is None and is_correct:
        reward = _settle_reward(kingdom, Difficulty(question.difficulty), is_patched, now)
    elif challenge is None:
        kingdom.combo = 0
    view = AnswerView(
        is_correct=is_correct,
        correct_answer=question.correct_answer,
        explanation=question.explanation,
        gold_earned=reward.gold_earned,
        gold_lost=reward.gold_lost,
        knowledge_earned=reward.knowledge_earned,
        combo=kingdom.combo,
        challenge=challenge,
        review=review,
    )
    db.commit()
    return view


def _ask_due_review(db: Session, user_id: UUID, now: datetime) -> QuestionView | None:
    review = find_due_review(db, user_id, now)
    if review is None:
        return None
    return ask_review(db, new_attempt(user_id, AttemptContext.REVIEW, now), review)


def _lock_attempt(db: Session, user_id: UUID, attempt_id: UUID) -> Attempt:
    attempt = db.scalar(
        select(Attempt)
        .where(Attempt.id == attempt_id, Attempt.user_id == user_id)
        .with_for_update()
    )
    if attempt is None:
        raise GameError("ATTEMPT_NOT_FOUND", "Không tìm thấy câu hỏi này.")
    if attempt.answered_at is not None:
        raise GameError("ALREADY_ANSWERED", "Bạn đã trả lời câu này rồi.")
    return attempt


def _settle_reward(
    kingdom: Kingdom, difficulty: Difficulty, is_patched: bool, now: datetime
) -> Reward:
    kingdom.combo += 1
    knowledge = KNOWLEDGE_POINTS[difficulty] + (PATCH_KNOWLEDGE if is_patched else 0)
    kingdom.knowledge_points += knowledge

    gold = gold_reward(difficulty, kingdom.combo) + (PATCH_GOLD if is_patched else 0)
    before = settled_gold(kingdom, now)
    after = deposit(before, gold, gold_capacity(kingdom.treasury_level))
    save_gold(kingdom, after)
    earned = after.gold - before.gold
    return Reward(earned, gold - earned, knowledge)
