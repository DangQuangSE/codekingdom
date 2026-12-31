import re
from pathlib import Path

from codekingdom.core.quiz.constants import CHOICE_COUNT
from codekingdom.core.skills.enums import Topic
from generator.sandbox.enums import RunStatus

TEMPLATE_FOLDER = Path("generator/templates")
TEMPLATE_PATTERN = "**/*.toml"
OUTPUT_FILES = {topic: f"{topic}-variants.jsonl" for topic in Topic}

PLACEHOLDER = re.compile(r"\{\{(\w+)\}\}")
MAX_TEMPLATE_KEY_LENGTH = 70
KEY_HASH_LENGTH = 8
DISTRACTOR_COUNT = CHOICE_COUNT - 1
PARALLEL_RUNS = 4

UNKNOWN_VALUES = "thiếu giá trị cho {names}"
UNUSED_VALUES = "giá trị không dùng đến: {names}"
REPEATED_CODE = "trùng code với biến thể khác"
NO_OUTPUT = "không in ra gì"
ANSWER_AMONG_DISTRACTORS = "lựa chọn nhiễu trùng đáp án: {answer}"
RUN_PROBLEMS = {
    RunStatus.FAILED: "chạy bị lỗi",
    RunStatus.KILLED: "quá giờ hoặc quá bộ nhớ",
    RunStatus.TOO_LONG: "output quá dài",
    RunStatus.UNSTABLE: "hai lần chạy cho kết quả khác nhau",
    RunStatus.UNORDERED: "thứ tự các dòng không duy nhất, cần ORDER BY đầy đủ",
}
PROBLEM = "{key}, biến thể {number}: {reason}"
INVALID_FILE = "{path}: {reason}"

BUILT = "Đã tạo {count} biến thể từ {templates} mẫu câu.\n"
