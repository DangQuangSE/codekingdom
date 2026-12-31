from collections.abc import Sequence

import numpy as np

from codekingdom.core.quiz.enums import QuestionKind
from codekingdom.services.content.question_records import QuestionRecord
from generator.knowledge.candidates import Candidate
from generator.knowledge.constants import SAME_QUESTION
from generator.llm.embedding import Embedder


def drop_repeats(
    candidates: Sequence[Candidate], existing: Sequence[QuestionRecord], embedder: Embedder
) -> list[Candidate]:
    if not candidates:
        return []
    # Câu đoán output đều chung một lời hỏi, so vào đây chỉ gây nhiễu.
    known = [question for question in existing if question.kind is QuestionKind.KNOWLEDGE]
    questions = [*known, *(candidate.question for candidate in candidates)]
    vectors = embedder.embed([_text(question) for question in questions])
    kept_rows = list(range(len(known)))
    kept = []
    for row, candidate in enumerate(candidates, start=len(known)):
        # So với cả câu đã có trong game lẫn các câu vừa được giữ.
        if kept_rows and np.max(vectors[kept_rows] @ vectors[row]) >= SAME_QUESTION:
            continue
        kept_rows.append(row)
        kept.append(candidate)
    return kept


def _text(question: QuestionRecord) -> str:
    return f"{question.prompt}\n{question.correct_answer}"
