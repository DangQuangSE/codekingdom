from collections.abc import Sequence
from dataclasses import dataclass


@dataclass(frozen=True)
class Answer:
    question: str
    skill: str
    is_correct: bool
    guess: float


# Các lượt trả lời của một người, theo thứ tự thời gian.
History = Sequence[Answer]
