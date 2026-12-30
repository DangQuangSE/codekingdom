import sys
from collections import Counter, defaultdict
from collections.abc import Collection, Sequence
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from codekingdom.core.quiz.enums import Difficulty
from codekingdom.core.skills.enums import Skill
from codekingdom.db.models import Attempt, Question, UserSkill
from codekingdom.db.session import get_engine
from codekingdom.oracle.constants import REPEAT_GAP
from codekingdom.oracle.elo import guess_chance
from codekingdom.oracle.supply import count_suitable
from codekingdom.services.content.constants import (
    ACTIVE_WINDOW,
    LOW_SUPPLY,
    MAX_REPORTED_PLAYERS,
    MAX_REPORTED_QUESTIONS,
    SUPPLY_HEADER,
    SUPPLY_NOTE,
    SUPPLY_ROW,
)


@dataclass(frozen=True)
class SkillSupply:
    skill: Skill
    questions: dict[Difficulty, int]
    players: int
    running_out: int


def measure_supply(db: Session, now: datetime) -> list[SkillSupply]:
    questions = db.scalars(
        select(Question)
        .where(Question.is_active)
        .order_by(Question.id)
        .limit(MAX_REPORTED_QUESTIONS)
    )
    by_skill: dict[str, list[Question]] = defaultdict(list)
    for question in questions:
        by_skill[question.skill].append(question)

    active = _active_players(db, now)
    seen = _recently_seen(db, active, now)
    players: Counter[str] = Counter()
    running_out: Counter[str] = Counter()
    for user_id, skill, rating in _ratings_of(db, active):
        unseen = [question for question in by_skill[skill] if question.id not in seen[user_id]]
        players[skill] += 1
        running_out[skill] += _count_suitable(rating, unseen) < LOW_SUPPLY
    return [
        SkillSupply(skill, _per_difficulty(by_skill[skill]), players[skill], running_out[skill])
        for skill in Skill
    ]


def _active_players(db: Session, now: datetime) -> Sequence[UUID]:
    return db.scalars(
        select(Attempt.user_id)
        .where(Attempt.answered_at > now - ACTIVE_WINDOW)
        .group_by(Attempt.user_id)
        .order_by(func.max(Attempt.answered_at).desc(), Attempt.user_id)
        .limit(MAX_REPORTED_PLAYERS)
    ).all()


# Hai truy vấn dưới không cần LIMIT riêng: số người đã có giới hạn, và mỗi người chỉ có
# tối đa một dòng cho mỗi câu hỏi hay kỹ năng. Cắt thêm sẽ làm số liệu sai mà không ai biết.
def _recently_seen(db: Session, players: Collection[UUID], now: datetime) -> dict[UUID, set[UUID]]:
    rows = db.execute(
        select(Attempt.user_id, Attempt.question_id)
        .where(Attempt.user_id.in_(players), Attempt.asked_at > now - REPEAT_GAP)
        .distinct()
    )
    seen: dict[UUID, set[UUID]] = defaultdict(set)
    for user_id, question_id in rows:
        seen[user_id].add(question_id)
    return seen


def _ratings_of(db: Session, players: Collection[UUID]) -> list[tuple[UUID, str, float]]:
    rows = db.execute(
        select(UserSkill.user_id, UserSkill.skill, UserSkill.rating).where(
            UserSkill.user_id.in_(players)
        )
    )
    return [(user_id, skill, rating) for user_id, skill, rating in rows if rating is not None]


def _count_suitable(rating: float, questions: Sequence[Question]) -> int:
    return count_suitable(
        rating,
        (
            (question.difficulty_rating, guess_chance(question.options is not None))
            for question in questions
        ),
    )


def _per_difficulty(questions: Sequence[Question]) -> dict[Difficulty, int]:
    counts = Counter(question.difficulty for question in questions)
    return {difficulty: counts[difficulty] for difficulty in Difficulty}


def main() -> int:
    with Session(get_engine()) as db:
        supplies = measure_supply(db, db.execute(select(func.now())).scalar_one())
    sys.stdout.write(SUPPLY_HEADER)
    for supply in supplies:
        sys.stdout.write(
            SUPPLY_ROW.format(
                skill=supply.skill,
                easy=supply.questions[Difficulty.EASY],
                medium=supply.questions[Difficulty.MEDIUM],
                hard=supply.questions[Difficulty.HARD],
                players=supply.players,
                running_out=supply.running_out,
            )
        )
    sys.stdout.write(
        SUPPLY_NOTE.format(low=LOW_SUPPLY, days=REPEAT_GAP.days, players=MAX_REPORTED_PLAYERS)
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
