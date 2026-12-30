import re

from codekingdom.core.quiz.enums import Difficulty
from codekingdom.core.skills.enums import Topic

GUESS_COUNT = 10
# Đủ cao để các lần đoán khác nhau, vì cần nhiều cách sai khác nhau làm lựa chọn nhiễu.
GUESS_TEMPERATURE = 1.0
NO_GUESS = ""
CELL_BORDER = re.compile(r" *\| *")
# Khác nhau chỉ ở những ký tự này thì LLM vẫn hiểu đúng, và người chơi không phân biệt được.
UNSEEN_DIFFERENCE = re.compile(r"[\s,|\"']+")

# Tỷ lệ đoán sai từ mức này trở lên thì gợi ý độ khó tương ứng, xét từ khó đến dễ.
WRONG_SHARE_LEVELS = (
    (0.6, Difficulty.HARD),
    (0.2, Difficulty.MEDIUM),
    (0.0, Difficulty.EASY),
)

GUESS_REQUEST = {
    Topic.PYTHON: (
        "What does this Python 3.13 program print? It runs without errors.\n"
        "Reply with the exact text it prints, keeping the line breaks.\n\n{code}"
    ),
    Topic.SQL: (
        "What rows does this PostgreSQL 17 query return? It runs without errors.\n"
        "Reply with one row per line and no header. Write NULL as NULL. Put ' | ' between two "
        "columns; a row with a single column has no '|'.\n\n{code}"
    ),
}
REPLY_FORMAT = (
    '\n\nReply as JSON: {"steps": "<one or two short sentences of reasoning>", '
    '"output": "<the exact text>"}'
)

TABLE_HEADER = "Nhóm               Số câu  Đoán đúng\n"
TABLE_ROW = "{name:<19}{questions:>6}{right_share:>11.1%}\n"
TOTAL_NAME = "Tất cả"
MEASURED = "\n{model}, đoán {count} lần mỗi câu, chỉ nháp một hai câu ngắn trước khi trả lời.\n"
