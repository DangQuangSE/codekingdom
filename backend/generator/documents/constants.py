import re
from pathlib import Path

from codekingdom.core.skills.enums import Topic

PAGE_FOLDER = Path("data/documents")
DOWNLOAD_LIMIT_SECONDS = 30

_PYTHON = "https://docs.python.org/3.13/"
_POSTGRES = "https://www.postgresql.org/docs/17/"
PAGES = {
    Topic.PYTHON: tuple(
        f"{_PYTHON}{name}.html"
        for name in (
            "tutorial/introduction",
            "tutorial/controlflow",
            "tutorial/datastructures",
            "tutorial/classes",
            "faq/programming",
            "howto/functional",
            "library/functions",
            "library/stdtypes",
            "reference/datamodel",
            "reference/expressions",
        )
    ),
    Topic.SQL: tuple(
        f"{_POSTGRES}{name}.html"
        for name in (
            "tutorial-join",
            "tutorial-agg",
            "tutorial-window",
            "queries-table-expressions",
            "queries-order",
            "sql-expressions",
            "functions-aggregate",
            "functions-comparison",
            "functions-conditional",
            "functions-subquery",
            "functions-window",
        )
    ),
}

SECTION_TAGS = {"section", "div", "dl"}
SECTION_CLASS = re.compile(r"\bsect\d\b")
HEADING = re.compile(r"h[1-6]")
SKIPPED_TAGS = {"script", "style", "nav"}
BLOCK_TAGS = {"p", "pre", "li", "dt", "dd", "tr", "table", "div", "section", "dl"}
# Ký hiệu của đường dẫn tới chính đề mục, không phải nội dung.
HEADING_MARKS = re.compile(r"[¶#]\s*$")

MIN_CHUNK_LENGTH = 200
MAX_CHUNK_LENGTH = 2_000
