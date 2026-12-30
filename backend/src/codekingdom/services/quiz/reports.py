from datetime import datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from codekingdom.db.models import Attempt, QuestionReport
from codekingdom.services.errors import GameError
from codekingdom.services.quiz.constants import ATTEMPT_NOT_FOUND


def report_question(
    db: Session, user_id: UUID, attempt_id: UUID, reason: str, now: datetime
) -> None:
    question_id = db.scalar(
        select(Attempt.question_id).where(Attempt.id == attempt_id, Attempt.user_id == user_id)
    )
    if question_id is None:
        raise GameError(*ATTEMPT_NOT_FOUND)
    report = insert(QuestionReport).values(
        user_id=user_id, question_id=question_id, reason=reason, reported_at=now
    )
    db.execute(
        report.on_conflict_do_update(
            index_elements=[QuestionReport.user_id, QuestionReport.question_id],
            set_={"reason": reason, "reported_at": now},
        )
    )
    db.commit()
