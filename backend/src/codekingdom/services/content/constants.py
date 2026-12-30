from pathlib import Path

from codekingdom.core.quiz.constants import CHOICE_COUNT

CONTENT_FOLDER = Path("content/questions")
CONTENT_PATTERN = "*.jsonl"
ID_NAMESPACE = "codekingdom/questions"

KEY_PATTERN = r"^[a-z0-9]+(-[a-z0-9]+)*$"
MAX_KEY_LENGTH = 80

CODE_REQUIRED = "câu đoán output phải có code"
OPTIONS_REQUIRED = "câu kiến thức phải có lựa chọn, vì không chấm được câu tự gõ"
WRONG_OPTION_COUNT = f"cần đúng {CHOICE_COUNT} lựa chọn khác nhau"
ANSWER_NOT_IN_OPTIONS = "đáp án không nằm trong các lựa chọn"
DUPLICATE_KEY = "trùng key {key}"

NO_FILES = "Không thấy file .jsonl nào trong {folder}\n"
SYNC_SUMMARY = "Thêm {added}, cập nhật {updated}, gỡ {retired} câu.\n"
