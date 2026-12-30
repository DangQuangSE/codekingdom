"""Trình độ của người chơi theo từng kỹ năng, và độ khó của từng câu hỏi."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from codekingdom.core.skills.skills import TOPIC_OF, Skill
from codekingdom.db.models import Question, UserSkill
from codekingdom.oracle.elo import Ratings, guess_chance, starting_skill, update


def load_skills(db: Session, user_id: UUID) -> dict[Skill, float]:
    """Trình độ ở mọi kỹ năng đã mở. Kỹ năng chưa trả lời câu nào thì lấy giá trị đoán."""
    rows = db.scalars(select(UserSkill).where(UserSkill.user_id == user_id)).all()
    known = {Skill(row.skill): row.rating for row in rows if row.rating is not None}
    return {
        skill: known.get(skill, _estimate(skill, known)) for skill in (Skill(r.skill) for r in rows)
    }


def learn_from_answer(db: Session, user_id: UUID, question: Question, is_correct: bool) -> None:
    """Gọi khi đang giữ khóa `kingdoms`, nên không có lượt nào khác của người này chen vào."""
    skill = Skill(question.skill)
    before = Ratings(load_skills(db, user_id)[skill], question.difficulty_rating)
    after = update(before, guess_chance(question.options is not None), is_correct)

    row = db.get_one(UserSkill, (user_id, skill))
    row.rating = after.skill
    row.answered_count += 1
    # Cộng ngay trong database, vì nhiều người có thể trả lời cùng một câu cùng lúc.
    question.difficulty_rating = Question.difficulty_rating + (after.difficulty - before.difficulty)


def _estimate(skill: Skill, known: dict[Skill, float]) -> float:
    return starting_skill(
        [rating for other, rating in known.items() if TOPIC_OF[other] is TOPIC_OF[skill]]
    )
