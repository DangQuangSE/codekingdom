"""Sổ Sửa Bug: câu trả lời sai được hẹn ôn lại bằng một câu tương tự."""

from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from codekingdom.core.quiz.reviews import REVIEW_GAPS, ReviewPlan, first_plan, next_plan
from codekingdom.core.quiz.rewards import Difficulty
from codekingdom.core.skills.skills import Skill
from codekingdom.db.models import Attempt, Question, Review

MAX_SHOWN = 50


class ReviewStatus(StrEnum):
    OPENED = "opened"
    ADVANCED = "advanced"
    RESTARTED = "restarted"
    PATCHED = "patched"


@dataclass(frozen=True)
class ReviewResult:
    status: ReviewStatus
    due_at: datetime | None


@dataclass(frozen=True)
class ReviewView:
    id: UUID
    skill: Skill
    difficulty: Difficulty
    prompt: str
    code: str | None
    passed: int
    due_at: datetime
    is_due: bool


@dataclass(frozen=True)
class NotebookView:
    due_count: int
    open_count: int
    reviews_to_patch: int
    reviews: list[ReviewView]


def find_due_review(db: Session, user_id: UUID, now: datetime) -> Review | None:
    return db.scalar(
        select(Review)
        .where(Review.user_id == user_id, Review.due_at <= now)
        .order_by(Review.due_at, Review.id)
        .limit(1)
    )


def record_review(
    db: Session, attempt: Attempt, is_correct: bool, now: datetime
) -> ReviewResult | None:
    """Trả None nếu câu trả lời này không làm Sổ Sửa Bug thay đổi."""
    if attempt.review_id is not None:
        review = db.get_one(Review, attempt.review_id)
        plan = next_plan(review.passed, is_correct, now)
        status = _status(plan, is_correct)
    elif is_correct:
        return None
    else:
        review = _find_or_add(db, attempt)
        plan = first_plan(now)
        status = ReviewStatus.OPENED
    review.passed = plan.passed
    review.due_at = plan.due_at
    return ReviewResult(status, plan.due_at)


def view_notebook(db: Session, user_id: UUID, now: datetime) -> NotebookView:
    is_open = (Review.user_id == user_id, Review.due_at.is_not(None))
    due_count, open_count = db.execute(
        select(func.count().filter(Review.due_at <= now), func.count()).where(*is_open)
    ).one()
    rows = db.execute(
        select(Review, Question)
        .join(Question, Question.id == Review.question_id)
        .where(*is_open)
        .order_by(Review.due_at, Review.id)
        .limit(MAX_SHOWN)
    )
    return NotebookView(
        due_count=due_count,
        open_count=open_count,
        reviews_to_patch=len(REVIEW_GAPS),
        reviews=[
            _to_view(review, question, due_at, now)
            for review, question in rows
            if (due_at := review.due_at) is not None
        ],
    )


def _find_or_add(db: Session, attempt: Attempt) -> Review:
    """Sai lại một câu đã có trong sổ thì hẹn lại từ đầu, không ghi thành hai bug."""
    review = db.scalar(
        select(Review).where(
            Review.user_id == attempt.user_id, Review.question_id == attempt.question_id
        )
    )
    if review is None:
        review = Review(user_id=attempt.user_id, question_id=attempt.question_id)
        db.add(review)
    return review


def _status(plan: ReviewPlan, is_correct: bool) -> ReviewStatus:
    if not is_correct:
        return ReviewStatus.RESTARTED
    return ReviewStatus.PATCHED if plan.due_at is None else ReviewStatus.ADVANCED


def _to_view(review: Review, question: Question, due_at: datetime, now: datetime) -> ReviewView:
    return ReviewView(
        id=review.id,
        skill=Skill(question.skill),
        difficulty=Difficulty(question.difficulty),
        prompt=question.prompt,
        code=question.code,
        passed=review.passed,
        due_at=due_at,
        is_due=due_at <= now,
    )
