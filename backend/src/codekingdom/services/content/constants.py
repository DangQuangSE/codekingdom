from datetime import timedelta
from pathlib import Path

from codekingdom.core.quiz.constants import CHOICE_COUNT

CONTENT_FOLDER = Path("content/questions")
CONTENT_PATTERN = "*.jsonl"
ID_NAMESPACE = "codekingdom/questions"

KEY_PATTERN = r"^[a-z0-9]+(-[a-z0-9]+)*$"
MAX_KEY_LENGTH = 80

# Vừa màn hình điện thoại rộng 360px. Dài hơn thì phải vuốt ngang mới đọc hết code.
MAX_CODE_LINE_LENGTH = 34

CODE_REQUIRED = "câu đoán output phải có code"
CODE_TOO_WIDE = f"mỗi dòng code tối đa {MAX_CODE_LINE_LENGTH} ký tự để vừa điện thoại: {{line}}"
OPTIONS_REQUIRED = "câu kiến thức phải có lựa chọn, vì không chấm được câu tự gõ"
WRONG_OPTION_COUNT = f"cần đúng {CHOICE_COUNT} lựa chọn khác nhau"
ANSWER_NOT_IN_OPTIONS = "đáp án không nằm trong các lựa chọn"
DUPLICATE_KEY = "trùng key {key}"

NO_FILES = "Không thấy file .jsonl nào trong {folder}\n"
SYNC_SUMMARY = "Thêm {added}, cập nhật {updated}, gỡ {retired} câu.\n"

ACTIVE_WINDOW = timedelta(days=30)
MAX_REPORTED_PLAYERS = 1000
MAX_REPORTED_QUESTIONS = 10_000
LOW_SUPPLY = 5

SUPPLY_HEADER = "Kỹ năng            Dễ  Vừa  Khó  Người chơi  Sắp hết câu\n"
SUPPLY_ROW = "{skill:<17}{easy:>4}{medium:>5}{hard:>5}{players:>12}{running_out:>13}\n"
SUPPLY_NOTE = (
    "Sắp hết câu: số người còn dưới {low} câu vừa sức chưa gặp trong {days} ngày.\n"
    "Tính trên tối đa {players} người trả lời gần đây nhất.\n"
)
