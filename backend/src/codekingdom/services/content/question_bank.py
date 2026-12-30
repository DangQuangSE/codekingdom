"""Nạp câu hỏi đã duyệt vào database: python -m codekingdom.services.content.question_bank"""

import sys
from dataclasses import dataclass
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from codekingdom.db.models import Question
from codekingdom.db.session import get_engine
from codekingdom.oracle.elo import STARTING_DIFFICULTY
from codekingdom.services.content.question_records import (
    InvalidQuestionsError,
    QuestionRecord,
    parse_questions,
)

CONTENT = Path("content/questions")


@dataclass(frozen=True)
class SyncResult:
    added: int
    updated: int
    retired: int


def sync_questions(db: Session, records: list[QuestionRecord]) -> SyncResult:
    """Đưa bảng `questions` về đúng nội dung các file.

    Câu không còn trong file thì ngừng hỏi chứ không xóa, vì lượt trả lời cũ vẫn trỏ tới nó.
    """
    existing = {question.id: question for question in db.scalars(select(Question))}
    added = 0
    for record in records:
        question = existing.pop(record.question_id, None)
        if question is None:
            question = Question(id=record.question_id)
            db.add(question)
            added += 1
        _copy(record, question)

    retired = [question for question in existing.values() if question.is_active]
    for question in retired:
        question.is_active = False
    db.commit()
    return SyncResult(added=added, updated=len(records) - added, retired=len(retired))


def _copy(record: QuestionRecord, question: Question) -> None:
    # Giữ điểm độ khó đã học từ người chơi, trừ khi người soạn đổi mức độ khó.
    if question.difficulty != record.difficulty:
        question.difficulty_rating = STARTING_DIFFICULTY[record.difficulty]
    question.skill = record.skill
    question.kind = record.kind
    question.difficulty = record.difficulty
    question.prompt = record.prompt
    question.code = record.code
    question.options = record.options
    question.correct_answer = record.correct_answer
    question.explanation = record.explanation
    question.template_key = record.template_key
    question.source = record.source
    question.is_active = True


def read_content(folder: Path) -> dict[str, str]:
    return {path.name: path.read_text(encoding="utf-8") for path in sorted(folder.glob("*.jsonl"))}


def main() -> int:
    files = read_content(CONTENT)
    if not files:
        # Không có file mà vẫn chạy tiếp thì mọi câu hỏi sẽ bị gỡ.
        sys.stderr.write(f"Không thấy file .jsonl nào trong {CONTENT.resolve()}\n")
        return 1
    try:
        records = parse_questions(files)
    except InvalidQuestionsError as error:
        sys.stderr.write(f"{error}\n")
        return 1
    with Session(get_engine()) as db:
        result = sync_questions(db, records)
    sys.stdout.write(f"Thêm {result.added}, cập nhật {result.updated}, gỡ {result.retired} câu.\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
