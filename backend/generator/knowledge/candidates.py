import json
import tomllib
from collections.abc import Sequence
from pathlib import Path

from pydantic import BaseModel, ConfigDict

from codekingdom.services.content.question_records import QuestionRecord
from generator.knowledge.enums import Decision


class Candidate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    decision: Decision = Decision.UNDECIDED
    # Bắt buộc khi bỏ câu, để biết LLM hay sai kiểu gì.
    reason: str = ""
    topic: str
    # Câu trong tài liệu gốc chứng minh đáp án, để người duyệt đối chiếu nhanh.
    evidence: str
    question: QuestionRecord


class _CandidateFile(BaseModel):
    candidates: list[Candidate]


def read_candidates(path: Path) -> list[Candidate]:
    content = tomllib.loads(path.read_text(encoding="utf-8"))
    return _CandidateFile.model_validate(content).candidates


def write_candidates(candidates: Sequence[Candidate], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = "\n".join(_to_toml(candidate) for candidate in candidates)
    path.write_text(text, encoding="utf-8", newline="\n")


def _to_toml(candidate: Candidate) -> str:
    review = candidate.model_dump(mode="json", exclude={"question"})
    question = candidate.question.model_dump(mode="json", exclude_none=True)
    lines = ["[[candidates]]", *_fields(review), "[candidates.question]", *_fields(question)]
    return "\n".join(lines) + "\n"


def _fields(values: dict[str, str | list[str]]) -> list[str]:
    return [f"{name} = {_value(value)}" for name, value in values.items()]


def _value(value: str | list[str]) -> str:
    # Chuỗi JSON cũng là chuỗi TOML hợp lệ. Mỗi lựa chọn một dòng để dễ duyệt.
    if isinstance(value, str):
        return json.dumps(value, ensure_ascii=False)
    items = "".join(f"  {_value(item)},\n" for item in value)
    return f"[\n{items}]"
