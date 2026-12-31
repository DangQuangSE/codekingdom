import pytest
from generator.variants.command import write_variants
from generator.variants.templates import read_templates

from codekingdom.services.content.question_bank import read_content
from codekingdom.services.content.question_records import QuestionRecord, parse_questions

FIELDS = {
    "kind": "output",
    "difficulty": "EASY",
    "prompt": "In ra gì?",
    "code": "1",
    "correct_answer": "1",
    "explanation": "Số 1.",
}


def test_written_variants_can_be_loaded_again(tmp_path):
    records = [
        QuestionRecord(key="py-a", skill="python_types", **FIELDS),
        QuestionRecord(key="sql-a", skill="sql_join", **FIELDS),
    ]
    write_variants(records, tmp_path)
    files = read_content(tmp_path)
    assert parse_questions(files) == records
    assert {name: content.count("\n") for name, content in files.items()} == {
        "python-variants.jsonl": 1,
        "sql-variants.jsonl": 1,
    }


@pytest.mark.parametrize("content", ["key = ", 'key = "py-a"\nunknown = 1'])
def test_a_broken_template_file_is_named(tmp_path, content):
    (tmp_path / "broken.toml").write_text(content, encoding="utf-8")
    with pytest.raises(ValueError, match="broken.toml"):
        read_templates(tmp_path)
