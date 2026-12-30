from pathlib import Path

import pytest
from generator.sandbox.python import PythonSandbox
from generator.variants.build import build_variants
from generator.variants.templates import read_templates

from codekingdom.core.skills.enums import Topic
from codekingdom.services.content.question_bank import read_content
from codekingdom.services.content.question_records import parse_questions

BACKEND = Path(__file__).parents[3]


@pytest.mark.docker
def test_committed_variants_match_a_fresh_run(database):
    templates = read_templates(BACKEND / "generator" / "templates")
    report = build_variants(templates, {Topic.PYTHON: PythonSandbox(), Topic.SQL: database})
    committed = parse_questions(read_content(BACKEND / "content" / "questions"))
    assert report.problems == []
    assert sorted(report.records, key=lambda record: record.key) == sorted(
        (record for record in committed if record.template_key), key=lambda record: record.key
    )
