import re
from pathlib import Path

from codekingdom.core.quiz.constants import CHOICE_COUNT
from codekingdom.core.skills.enums import Topic

CANDIDATE_FILE = Path("data/knowledge_candidates.toml")
REVIEW_FILE = Path("generator/reviews/knowledge.toml")
PUBLISHED_FILES = {topic: f"{topic}-documents.jsonl" for topic in Topic}
CHUNKS_PER_TOPIC = 3
WRONG_COUNT = CHOICE_COUNT - 1

WRITE_ATTEMPTS = 2
WRITE_TEMPERATURE = 0.7
ANSWER_ATTEMPTS = 3
ANSWER_TEMPERATURE = 0.7

MAX_PROMPT_LENGTH = 220
MAX_OPTION_LENGTH = 110
MIN_EVIDENCE_LENGTH = 20
# Lời hỏi tự liệt kê "A. ... B. ..." thì trùng với các lựa chọn hiện bên dưới.
LISTED_OPTION = re.compile(r"(?:^|\s)B[.:)]\s")
# Đọc thử các cặp do LLM viết: từ mức này trở lên phần lớn là cùng một câu hỏi, dưới mức này
# phần lớn chỉ chung chủ đề.
SAME_QUESTION = 0.8

KEY_PREFIX = {Topic.PYTHON: "py-doc", Topic.SQL: "sql-doc"}
KEY_HASH_LENGTH = 10
LANGUAGE = {Topic.PYTHON: "Python 3.13", Topic.SQL: "PostgreSQL 17"}

WRITE_REQUEST = """\
Write one multiple-choice question that checks whether a student understands {language}.

Topic: {topic}
Use only facts stated in this passage of the official documentation, "{title}":
<passage>
{text}
</passage>

Rules:
- "evidence": copy, word for word, the one sentence of the passage that proves the answer.
- "prompt": the question, in natural Vietnamese with full diacritics, at most 200 characters. It \
must make sense without seeing the passage, so never mention the passage or the documentation. \
Ask one thing, in one sentence, with at most one line of code, and never list the options inside it.
- "correct_answer" and the {wrong_count} "wrong_answers" are in Vietnamese, short, similar in \
length and style. Each wrong answer is a mistake that students really make, and is clearly false. \
No wrong answer may say the same thing as the right one in other words.
- "explanation": one or two sentences in Vietnamese that say why the answer is right.
- Keep code, keywords and technical terms such as iterator, tuple, NULL in English. Write inline \
code without backticks.
- "difficulty": EASY if it is a basic fact, MEDIUM if it needs understanding, HARD if it is a \
subtle case.
- Ask about behaviour that matters when writing code, not about wording or history.
"""
ANSWER_REQUEST = """\
Answer this multiple-choice question about {language}, using the passage of the documentation.
<passage>
{text}
</passage>

{prompt}
{options}

Reply as JSON: {{"steps": "<one or two short sentences of reasoning>", \
"number": <the option number>}}
"""

BAD_REPLY = "LLM trả lời sai khuôn dạng"
TOO_LONG = "câu hỏi hoặc lựa chọn quá dài"
OPTIONS_IN_PROMPT = "lời hỏi liệt kê luôn các lựa chọn"
REPEATED_OPTIONS = "các lựa chọn trùng nhau"
NO_EVIDENCE = "câu trích dẫn không có trong tài liệu"
OTHER_ANSWER = "LLM trả lời lại ra đáp án khác"
SAME_AS_OTHER = "gần giống câu khác"

REJECTED_ROW = "{count:>5}  {reason}\n"
WRITTEN = "Viết {tried} câu, giữ {kept} câu trong {path}. Bị loại:\n"

STILL_UNDECIDED = "{key}: chưa duyệt"
DROPPED_WITHOUT_REASON = "{key}: bỏ mà chưa ghi lý do"
PUBLISHED = "Giữ {kept}/{total} câu ({share:.0%}). Lý do bỏ:\n"
