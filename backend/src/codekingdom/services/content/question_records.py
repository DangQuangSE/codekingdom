from typing import Self
from uuid import NAMESPACE_URL, UUID, uuid5

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator, model_validator
from pydantic_core import ErrorDetails

from codekingdom.core.quiz.constants import CHOICE_COUNT
from codekingdom.core.quiz.enums import Difficulty, QuestionKind
from codekingdom.core.skills.enums import Skill
from codekingdom.services.content.constants import (
    ANSWER_NOT_IN_OPTIONS,
    CODE_REQUIRED,
    CODE_TOO_WIDE,
    DUPLICATE_KEY,
    ID_NAMESPACE,
    KEY_PATTERN,
    MAX_CODE_LINE_LENGTH,
    MAX_KEY_LENGTH,
    OPTIONS_REQUIRED,
    WRONG_OPTION_COUNT,
)


class QuestionRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")

    key: str = Field(pattern=KEY_PATTERN, max_length=MAX_KEY_LENGTH)
    skill: Skill
    kind: QuestionKind
    difficulty: Difficulty
    prompt: str = Field(min_length=1)
    code: str | None = None
    options: list[str] | None = None
    correct_answer: str = Field(min_length=1)
    explanation: str = Field(min_length=1)
    template_key: str | None = Field(default=None, max_length=MAX_KEY_LENGTH)
    source: str | None = None

    @property
    def question_id(self) -> UUID:
        # Sinh từ `key`, nên nạp lại file không tạo câu trùng.
        return uuid5(NAMESPACE_URL, f"{ID_NAMESPACE}/{self.key}")

    @field_validator("code")
    @classmethod
    def check_code_fits_a_phone(cls, code: str | None) -> str | None:
        for line in (code or "").splitlines():
            if len(line) > MAX_CODE_LINE_LENGTH:
                raise ValueError(CODE_TOO_WIDE.format(line=line.strip()))
        return code

    @model_validator(mode="after")
    def check_answer_can_be_given(self) -> Self:
        if self.kind is QuestionKind.OUTPUT and not self.code:
            raise ValueError(CODE_REQUIRED)
        if self.options is None:
            if self.kind is QuestionKind.KNOWLEDGE:
                raise ValueError(OPTIONS_REQUIRED)
            return self
        if len(set(self.options)) != CHOICE_COUNT or len(self.options) != CHOICE_COUNT:
            raise ValueError(WRONG_OPTION_COUNT)
        if self.correct_answer not in self.options:
            raise ValueError(ANSWER_NOT_IN_OPTIONS)
        return self


class InvalidQuestionsError(Exception):
    def __init__(self, problems: list[str]) -> None:
        super().__init__("\n".join(problems))
        self.problems = problems


def parse_questions(files: dict[str, str]) -> list[QuestionRecord]:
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
                problems.append(f"{name}:{number}: {DUPLICATE_KEY.format(key=record.key)}")
            records[record.key] = record
    if problems:
        raise InvalidQuestionsError(problems)
    return list(records.values())


def _describe(detail: ErrorDetails) -> str:
    field = ".".join(str(part) for part in detail["loc"])
    return f"{field}: {detail['msg']}" if field else detail["msg"]
