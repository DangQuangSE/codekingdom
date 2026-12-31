import sys
from collections.abc import Sequence
from pathlib import Path

from codekingdom.core.skills.constants import TOPIC_OF
from codekingdom.core.skills.enums import Topic
from codekingdom.services.content.constants import CONTENT_FOLDER
from codekingdom.services.content.question_records import QuestionRecord
from generator.sandbox.python import PythonSandbox
from generator.sandbox.sql import SqlSandbox
from generator.variants.build import build_variants
from generator.variants.constants import BUILT, OUTPUT_FILES, TEMPLATE_FOLDER
from generator.variants.templates import read_templates


def write_variants(records: Sequence[QuestionRecord], folder: Path) -> None:
    for topic, name in OUTPUT_FILES.items():
        lines = [
            f"{record.model_dump_json(exclude_none=True)}\n"
            for record in records
            if TOPIC_OF[record.skill] is topic
        ]
        (folder / name).write_text("".join(lines), encoding="utf-8", newline="\n")


def main() -> int:
    templates = read_templates(TEMPLATE_FOLDER)
    with SqlSandbox() as sql:
        report = build_variants(templates, {Topic.PYTHON: PythonSandbox(), Topic.SQL: sql})
    if report.problems:
        sys.stderr.write("\n".join(report.problems) + "\n")
        return 1
    write_variants(report.records, CONTENT_FOLDER)
    sys.stdout.write(BUILT.format(count=len(report.records), templates=len(templates)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
