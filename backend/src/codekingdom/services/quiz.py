"""Vòng chơi ở Học Viện: nhận câu hỏi, trả lời, nhận thưởng."""

import random
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from codekingdom.core.buildings import gold_capacity
from codekingdom.core.gold import deposit
from codekingdom.core.questions import AttemptContext, QuestionKind, is_answer_correct
from codekingdom.core.rewards import KNOWLEDGE_POINTS, Difficulty, gold_reward
from codekingdom.core.skills import Skill
from codekingdom.db.models import Attempt, Kingdom, Question
from codekingdom.oracle.selection import Candidate, pick_random
from codekingdom.services.errors import GameError
from codekingdom.services.kingdoms import lock_kingdom, save_gold, settled_gold
from codekingdom.services.skills import unlocked_skills

MAX_CANDIDATES = 2000
ACADEMY_CONTEXTS = (AttemptContext.LEARN, AttemptContext.REVIEW)


@dataclass(frozen=True)
class QuestionView:
    attempt_id: UUID
    skill: Skill
    kind: QuestionKind
    difficulty: Difficulty
    prompt: str
    code: str | None
    options: list[str] | None


@dataclass(frozen=True)
class AnswerView:
    is_correct: bool
    correct_answer: str
    explanation: str
    gold_earned: int
    gold_lost: int
    knowledge_earned: int
    combo: int


def next_question(db: Session, user_id: UUID, now: datetime, rng: random.Random) -> QuestionView:
    # Khóa thành trì để bấm đúp không tạo hai lượt hỏi.
    lock_kingdom(db, user_id)
    view = _pending_question(db, user_id) or _ask(db, user_id, now, rng)
    db.commit()
    return view


def answer_question(
    db: Session, user_id: UUID, attempt_id: UUID, answer: str, now: datetime
) -> AnswerView:
    attempt = db.scalar(
        select(Attempt)
        .where(Attempt.id == attempt_id, Attempt.user_id == user_id)
        .with_for_update()
    )
    if attempt is None:
        raise GameError("ATTEMPT_NOT_FOUND", "Không tìm thấy câu hỏi này.")
    if attempt.answered_at is not None:
        raise GameError("ALREADY_ANSWERED", "Bạn đã trả lời câu này rồi.")
    question = db.get_one(Question, attempt.question_id)
    kingdom = lock_kingdom(db, user_id)

    is_correct = is_answer_correct(answer, question.correct_answer, question.options is not None)
    attempt.answer = answer
    attempt.answered_at = now
    attempt.is_correct = is_correct
    view = _reward(kingdom, question, now) if is_correct else _lose_combo(kingdom, question)
    db.commit()
    return view


def _pending_question(db: Session, user_id: UUID) -> QuestionView | None:
    """Trả lại câu đang dở, để không đổi câu liên tục nhằm né câu khó mà vẫn giữ combo."""
    row = db.execute(
        select(Attempt, Question)
        .join(Question, Question.id == Attempt.question_id)
        .where(
            Attempt.user_id == user_id,
            Attempt.answered_at.is_(None),
            Attempt.context.in_(ACADEMY_CONTEXTS),
        )
        .limit(1)
    ).first()
    return _to_view(row[0], row[1]) if row else None


def _ask(db: Session, user_id: UUID, now: datetime, rng: random.Random) -> QuestionView:
    candidates = _candidates(db, user_id)
    if not candidates:
        raise GameError("NO_QUESTIONS", "Học Viện chưa có câu hỏi nào.")
    question = db.get_one(Question, pick_random(candidates, now, rng).question_id)
    attempt = Attempt(
        user_id=user_id,
        question_id=question.id,
        asked_at=now,
        context=AttemptContext.LEARN,
        is_random=True,
    )
    db.add(attempt)
    db.flush()
    return _to_view(attempt, question)


def _candidates(db: Session, user_id: UUID) -> list[Candidate]:
    last_asked = (
        select(Attempt.question_id, func.max(Attempt.asked_at).label("asked_at"))
        .where(Attempt.user_id == user_id)
        .group_by(Attempt.question_id)
        .subquery()
    )
    rows = db.execute(
        select(Question.id, last_asked.c.asked_at)
        .outerjoin(last_asked, last_asked.c.question_id == Question.id)
        .where(Question.is_active, Question.skill.in_(unlocked_skills(user_id)))
        # Có thứ tự cố định thì cùng một hạt giống ngẫu nhiên luôn chọn cùng một câu.
        .order_by(Question.id)
        .limit(MAX_CANDIDATES)
    )
    return [Candidate(question_id, asked_at) for question_id, asked_at in rows]


def _reward(kingdom: Kingdom, question: Question, now: datetime) -> AnswerView:
    difficulty = Difficulty(question.difficulty)
    kingdom.combo += 1
    kingdom.knowledge_points += KNOWLEDGE_POINTS[difficulty]

    reward = gold_reward(difficulty, kingdom.combo)
    before = settled_gold(kingdom, now)
    after = deposit(before, reward, gold_capacity(kingdom.treasury_level))
    save_gold(kingdom, after)
    earned = after.gold - before.gold
    return AnswerView(
        is_correct=True,
        correct_answer=question.correct_answer,
        explanation=question.explanation,
        gold_earned=earned,
        gold_lost=reward - earned,
        knowledge_earned=KNOWLEDGE_POINTS[difficulty],
        combo=kingdom.combo,
    )


def _lose_combo(kingdom: Kingdom, question: Question) -> AnswerView:
    kingdom.combo = 0
    return AnswerView(
        is_correct=False,
        correct_answer=question.correct_answer,
        explanation=question.explanation,
        gold_earned=0,
        gold_lost=0,
        knowledge_earned=0,
        combo=0,
    )


def _to_view(attempt: Attempt, question: Question) -> QuestionView:
    return QuestionView(
        attempt_id=attempt.id,
        skill=Skill(question.skill),
        kind=QuestionKind(question.kind),
        difficulty=Difficulty(question.difficulty),
        prompt=question.prompt,
        code=question.code,
        options=question.options,
    )
