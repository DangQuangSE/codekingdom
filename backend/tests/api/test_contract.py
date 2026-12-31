from pathlib import Path

from codekingdom.api.export_openapi import render
from codekingdom.api.schemas.questions import QuestionOut


def test_question_never_exposes_the_answer():
    allowed = {"attempt_id", "context", "skill", "kind", "difficulty", "prompt", "code", "options"}
    assert set(QuestionOut.model_fields) == allowed


def test_openapi_file_is_up_to_date():
    committed = (Path(__file__).parents[2] / "openapi.json").read_text(encoding="utf-8")
    assert committed == render(), "Chạy: uv run python -m codekingdom.api.export_openapi"
