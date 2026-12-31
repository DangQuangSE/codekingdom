import sys
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict

from codekingdom.core.skills.constants import TOPIC_OF
from codekingdom.services.content.constants import CONTENT_FOLDER
from codekingdom.services.content.question_bank import read_content
from codekingdom.services.content.question_records import QuestionRecord, parse_questions
from generator.guessing.constants import GUESS_COUNT, MEASURED, TABLE_HEADER, TABLE_ROW
from generator.guessing.guesses import guess_output
from generator.guessing.report import score_groups
from generator.llm.client import LocalModel
from generator.llm.constants import MODEL, PARALLEL_QUESTIONS


def main() -> int:
    model = LocalModel()

    def score(record: QuestionRecord) -> tuple[QuestionRecord, float]:
        code = record.code or ""
        result = guess_output(model, TOPIC_OF[record.skill], code, record.correct_answer)
        return record, result.right_share

    # Chỉ biến thể của mẫu câu mới có đáp án lấy từ kết quả chạy thật.
    records = [
        record for record in parse_questions(read_content(CONTENT_FOLDER)) if record.template_key
    ]
    with ThreadPoolExecutor(PARALLEL_QUESTIONS) as pool:
        scores = list(pool.map(score, records))
    sys.stdout.write(MEASURED.format(model=MODEL, count=GUESS_COUNT))
    sys.stdout.write(TABLE_HEADER)
    for group in score_groups(scores):
        sys.stdout.write(TABLE_ROW.format(**asdict(group)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
