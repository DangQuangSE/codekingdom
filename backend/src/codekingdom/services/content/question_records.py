"""Khuôn dạng của một dòng trong `content/questions/*.jsonl`."""

from typing import Self
from uuid import NAMESPACE_URL, UUID, uuid5

from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator
from pydantic_core import ErrorDetails

from codekingdom.core.quiz.questions import CHOICE_COUNT, QuestionKind
from codekingdom.core.quiz.rewards import Difficulty
from codekingdom.core.skills.skills import Skill


class QuestionRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")

    key: str = Field(pattern=r"^[a-z0-9]+(-[a-z0-9]+)*$", max_length=80)
    skill: Skill
    kind: QuestionKind
    difficulty: Difficulty
    prompt: str = Field(min_length=1)
    code: str | None = None
    options: list[str] | None = None
    correct_answer: str = Field(min_length=1)
    explanation: str = Field(min_length=1)
    template_key: str | None = Field(default=None, max_length=80)
    source: str | None = None

    @property
    def question_id(self) -> UUID:
        """Sinh từ `key`, nên nạp lại file không tạo câu trùng và không làm mất lượt trả lời cũ."""
        return uuid5(NAMESPACE_URL, f"codekingdom/questions/{self.key}")

    @model_validator(mode="after")
    def check_answer_can_be_given(self) -> Self:
        if self.kind is QuestionKind.OUTPUT and not self.code:
            raise ValueError("câu đoán output phải có code")
        if self.options is None:
            if self.kind is QuestionKind.KNOWLEDGE:
                raise ValueError("câu kiến thức phải có lựa chọn, vì không chấm được câu tự gõ")
            return self
        if len(set(self.options)) != CHOICE_COUNT or len(self.options) != CHOICE_COUNT:
            raise ValueError(f"cần đúng {CHOICE_COUNT} lựa chọn khác nhau")
        if self.correct_answer not in self.options:
            raise ValueError("đáp án không nằm trong các lựa chọn")
        return self


class InvalidQuestionsError(Exception):
    def __init__(self, problems: list[str]) -> None:
        super().__init__("\n".join(problems))
        self.problems = problems


def parse_questions(files: dict[str, str]) -> list[QuestionRecord]:
    """Đọc hết rồi mới báo, để người soạn sửa mọi lỗi trong một lần. `files` là tên -> nội dung."""
    records: dict[str, QuestionRecord] = {}
    problems: list[str] = []
    for name, content in files.items():
        for number, line in enumerate(content.splitlines(), start=1):
            if not line.strip():
                continue
            try:
                record = QuestionRecord.model_validate_json(line)
            except ValidationError as error:
                problems += [f"{name}:{number}: {_describe(detail)}" for detail in error.errors()]
                continue
            if record.key in records:
                problems.append(f"{name}:{number}: trùng key {record.key}")
            records[record.key] = record
    if problems:
        raise InvalidQuestionsError(problems)
    return list(records.values())


def _describe(detail: ErrorDetails) -> str:
    field = ".".join(str(part) for part in detail["loc"])
    return f"{field}: {detail['msg']}" if field else detail["msg"]
