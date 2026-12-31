import random
from collections.abc import Collection
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from sqlalchemy import ColumnElement, func, select
from sqlalchemy.orm import Session

from codekingdom.core.quiz.enums import AttemptContext, Difficulty, QuestionKind
from codekingdom.core.skills.enums import Skill
from codekingdom.db.models import Attempt, Question, Review
from codekingdom.oracle.constants import MODEL_VERSION
from codekingdom.oracle.elo import guess_chance
from codekingdom.oracle.selection import (
    Candidate,
    Choice,
    choose_boss_question,
    choose_question,
    choose_review,
)
from codekingdom.services.errors import GameError
from codekingdom.services.quiz.constants import MAX_CANDIDATES, NO_QUESTIONS
from codekingdom.services.skills.ratings import load_skills
from codekingdom.services.skills.skills import unlocked_skills


@dataclass(frozen=True)
class QuestionView:
    attempt_id: UUID
    context: AttemptContext
    skill: Skill
    kind: QuestionKind
    difficulty: Difficulty
    prompt: str
    code: str | None
    options: list[str] | None


def find_pending(db: Session, *conditions: ColumnElement[bool]) -> QuestionView | None:
    row = db.execute(
        select(Attempt, Question)
        .join(Question, Question.id == Attempt.question_id)
        .where(Attempt.answered_at.is_(None), *conditions)
        .limit(1)
    ).first()
    return _to_view(row[0], row[1]) if row else None


def load_candidates(db: Session, user_id: UUID, excluded: Collection[UUID] = ()) -> list[Candidate]:
    last_asked = (
        select(Attempt.question_id, func.max(Attempt.asked_at).label("asked_at"))
        .where(Attempt.user_id == user_id)
        .group_by(Attempt.question_id)
        .subquery()
    )
    rows = db.execute(
        select(
            Question.id,
            Question.skill,
            Question.difficulty_rating,
            Question.options.is_not(None),
            Question.template_key,
            last_asked.c.asked_at,
        )
        .outerjoin(last_asked, last_asked.c.question_id == Question.id)
        .where(Question.is_active, Question.skill.in_(unlocked_skills(user_id)))
        # Có thứ tự cố định thì cùng một hạt giống ngẫu nhiên luôn chọn cùng một câu.
        .order_by(Question.id)
        .limit(MAX_CANDIDATES)
    )
    candidates = [
        Candidate(question_id, Skill(skill), difficulty, guess_chance(has_options), key, asked_at)
        for question_id, skill, difficulty, has_options, key, asked_at in rows
    ]
    if not candidates:
        raise GameError(*NO_QUESTIONS)
    # Thà hỏi lại câu cũ còn hơn để người chơi kẹt giữa chừng vì hết câu.
    return [c for c in candidates if c.question_id not in excluded] or candidates


def ask(
    db: Session, attempt: Attempt, candidates: list[Candidate], rng: random.Random
) -> QuestionView:
    skills = load_skills(db, attempt.user_id)
    return _save(db, attempt, choose_question(candidates, skills, attempt.asked_at, rng))


def ask_boss(
    db: Session, attempt: Attempt, candidates: list[Candidate], rng: random.Random
) -> QuestionView:
    skills = load_skills(db, attempt.user_id)
    return _save(db, attempt, choose_boss_question(candidates, skills, attempt.asked_at, rng))


def ask_review(db: Session, attempt: Attempt, review: Review) -> QuestionView:
    question = db.get_one(Question, review.question_id)
    skill = load_skills(db, attempt.user_id)[Skill(question.skill)]
    original = Candidate(
        question.id,
        Skill(question.skill),
        question.difficulty_rating,
        guess_chance(question.options is not None),
        question.template_key,
    )
    candidates = load_candidates(db, attempt.user_id)
    attempt.review_id = review.id
    return _save(db, attempt, choose_review(candidates, original, skill, attempt.asked_at))


def _save(db: Session, attempt: Attempt, choice: Choice) -> QuestionView:
    question = db.get_one(Question, choice.question_id)
    attempt.question_id = question.id
    attempt.is_random = choice.is_random
    attempt.predicted_p = choice.probability
    attempt.model_version = MODEL_VERSION
    db.add(attempt)
    db.flush()
    return _to_view(attempt, question)


def new_attempt(user_id: UUID, context: AttemptContext, now: datetime) -> Attempt:
    return Attempt(user_id=user_id, context=context, asked_at=now)


def _to_view(attempt: Attempt, question: Question) -> QuestionView:
    return QuestionView(
        attempt_id=attempt.id,
        context=AttemptContext(attempt.context),
        skill=Skill(question.skill),
        kind=QuestionKind(question.kind),
        difficulty=Difficulty(question.difficulty),
        prompt=question.prompt,
        code=question.code,
        options=question.options,
    )
