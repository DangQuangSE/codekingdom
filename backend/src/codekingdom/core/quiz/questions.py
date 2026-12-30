from enum import StrEnum

CHOICE_COUNT = 4


class QuestionKind(StrEnum):
    KNOWLEDGE = "knowledge"
    OUTPUT = "output"


class AttemptContext(StrEnum):
    """Vì sao người chơi gặp câu này."""

    LEARN = "learn"
    REVIEW = "review"
    CHALLENGE = "challenge"
    BOSS = "boss"


def is_answer_correct(answer: str, correct_answer: str, has_options: bool) -> bool:
    if has_options:
        return answer == correct_answer
    return _visible_text(answer) == _visible_text(correct_answer)


def _visible_text(output: str) -> str:
    """Bỏ phần người gõ không nhìn thấy: khoảng trắng cuối dòng và dòng trống ở cuối."""
    return "\n".join(line.rstrip() for line in output.splitlines()).rstrip("\n")
