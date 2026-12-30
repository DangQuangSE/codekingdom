from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass

from pydantic import BaseModel

from codekingdom.core.quiz.enums import Difficulty
from codekingdom.core.skills.enums import Topic
from generator.guessing.constants import (
    CELL_BORDER,
    GUESS_COUNT,
    GUESS_REQUEST,
    GUESS_TEMPERATURE,
    NO_GUESS,
    REPLY_FORMAT,
    UNSEEN_DIFFERENCE,
    WRONG_SHARE_LEVELS,
)
from generator.llm.client import LanguageModel, Question
from generator.sandbox.constants import COLUMN_SEPARATOR


class Guess(BaseModel):
    # Phải đứng trước `output`: không nháp thì LLM đoán bừa, các lần sai không giống người học.
    steps: str
    output: str


@dataclass(frozen=True)
class GuessResult:
    right: int
    wrong: list[str]

    @property
    def right_share(self) -> float:
        return self.right / (self.right + len(self.wrong))


def guess_output(model: LanguageModel, topic: Topic, code: str, answer: str) -> GuessResult:
    text = GUESS_REQUEST[topic].format(code=code) + REPLY_FORMAT
    guesses = [
        _guess(model, Question(text, seed, GUESS_TEMPERATURE)) for seed in range(GUESS_COUNT)
    ]
    wrong = [guess for guess in guesses if _look(guess) != _look(answer)]
    return GuessResult(len(guesses) - len(wrong), wrong)


def pick_distractors(wrong: Sequence[str], answer: str, count: int) -> list[str]:
    seen = Counter(guess for guess in wrong if guess != NO_GUESS and _has_columns_of(answer, guess))
    different: dict[str, str] = {}
    for guess, _ in seen.most_common():
        different.setdefault(_look(guess), guess)
    different.pop(_look(answer), None)
    return list(different.values())[:count]


def suggest_difficulty(wrong_share: float) -> Difficulty:
    return next(level for least, level in WRONG_SHARE_LEVELS if wrong_share >= least)


def _has_columns_of(answer: str, guess: str) -> bool:
    # Sai số cột thì người chơi loại được ngay mà không cần hiểu câu truy vấn.
    columns = answer.splitlines()[0].count(COLUMN_SEPARATOR)
    rows = [line.split(COLUMN_SEPARATOR) for line in guess.splitlines()]
    return all(len(row) == columns + 1 and all(row) for row in rows)


def _look(output: str) -> str:
    return UNSEEN_DIFFERENCE.sub(" ", output).strip()


def _guess(model: LanguageModel, question: Question) -> str:
    try:
        output = model.ask(question, Guess).output
    except ValueError:
        # Trả lời hỏng vẫn là một lần không đoán được, bỏ đi thì tỷ lệ đúng cao hơn thật.
        return NO_GUESS
    # LLM lúc viết "1|2", lúc viết "1 | 2". Để lẫn thì khoảng trắng làm lộ đáp án.
    aligned = CELL_BORDER.sub(COLUMN_SEPARATOR, output.strip("\n"))
    return "\n".join(line.rstrip() for line in aligned.splitlines())
