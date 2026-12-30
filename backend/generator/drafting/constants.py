from pathlib import Path

from codekingdom.core.skills.enums import Topic

IDEA_FILE = Path("generator/drafting/ideas.toml")
DRAFT_FOLDER = Path("generator/drafts")

DRAFT_ATTEMPTS = 4
DRAFT_TEMPERATURE = 0.7
MIN_VARIANTS = 4
ASKED_VARIANTS = 6

PROMPTS = {
    Topic.PYTHON: "Đoạn code này in ra gì?",
    Topic.SQL: "Câu truy vấn này trả về gì?",
}

TOPIC_RULES = {
    Topic.PYTHON: (
        "Write a Python 3.13 program that prints its result. It must end without an exception, "
        "use no input, files, time or randomness, and never print a set or a memory address."
    ),
    Topic.SQL: (
        "Write a single PostgreSQL 17 query. Put its data in a WITH ... AS (VALUES ...) clause, "
        "one row per line. "
        "If it can return several rows, end with an ORDER BY that leaves no ties. "
        "Cast a column that holds only NULL."
    ),
}

DRAFT_REQUEST = """\
Write one quiz question template for students who predict the output of code.

The idea to test: {trap}

Rules:
- {topic_rules}
- Keep it short: at most 12 lines, output of at most 5 short lines, readable on a phone. \
Every line of code has at most {line_length} characters, so break long lines.
- No comments, and nothing in the code that gives the answer away.
- Put 1 to 3 placeholders such as {{{{size}}}} in the code. Every variant sets each one. A value \
is pasted into the code as it is, so it can also be a piece of code such as "items.append(3)".
- Give {variants} variants. They must be different situations, not one with other numbers. \
In some the idea changes the result, in others a small change means it does not.
- Every variant gives a different output, which cannot be read directly from the code.
- Use English names in the code.
- "explanation" is 1 or 2 plain sentences in Vietnamese with full diacritics. It says why the \
output is so, holds for every variant, and may use the placeholders.

An example of a good template about another idea:
{example}
"""
RETRY_REQUEST = """
Your previous template was refused:
{problems}
Write a corrected template.
"""

TOO_FEW_VARIANTS = "chỉ có {count} biến thể dùng được"
DRAFTED = "{key}: {variants} biến thể\n"
GUESSED = "{key}: LLM đoán đúng {right_share:.0%}, gợi ý {difficulty}\n"
NO_DRAFTS = "Không có bản nháp nào trong {folder}.\n"
REFUSED = "{key}: không viết được, {problems}\n"
NOTHING_LEFT = "Mọi ý tưởng đã có mẫu câu.\n"
