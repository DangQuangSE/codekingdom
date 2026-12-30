import sys
from collections import Counter
from collections.abc import Sequence
from pathlib import Path

from codekingdom.core.skills.constants import TOPIC_OF
from codekingdom.services.content.constants import CONTENT_FOLDER
from generator.knowledge.candidates import Candidate, read_candidates
from generator.knowledge.constants import (
    DROPPED_WITHOUT_REASON,
    PUBLISHED,
    PUBLISHED_FILES,
    REJECTED_ROW,
    REVIEW_FILE,
    STILL_UNDECIDED,
)
from generator.knowledge.enums import Decision


def find_unfinished(reviews: Sequence[Candidate]) -> list[str]:
    problems = []
    for review in reviews:
        if review.decision is Decision.UNDECIDED:
            problems.append(STILL_UNDECIDED.format(key=review.question.key))
        if review.decision is Decision.DROP and not review.reason:
            problems.append(DROPPED_WITHOUT_REASON.format(key=review.question.key))
    return problems


def publish(reviews: Sequence[Candidate], folder: Path) -> int:
    kept = [review.question for review in reviews if review.decision is Decision.KEEP]
    for topic, name in PUBLISHED_FILES.items():
        lines = [
            f"{question.model_dump_json(exclude_none=True)}\n"
            for question in kept
            if TOPIC_OF[question.skill] is topic
        ]
        (folder / name).write_text("".join(lines), encoding="utf-8", newline="\n")
    return len(kept)


def main() -> int:
    reviews = read_candidates(REVIEW_FILE)
    if problems := find_unfinished(reviews):
        sys.stderr.write("\n".join(problems) + "\n")
        return 1
    kept = publish(reviews, CONTENT_FOLDER)
    share = kept / len(reviews)
    sys.stdout.write(PUBLISHED.format(kept=kept, total=len(reviews), share=share))
    reasons = Counter(review.reason for review in reviews if review.decision is Decision.DROP)
    for reason, count in reasons.most_common():
        sys.stdout.write(REJECTED_ROW.format(count=count, reason=reason))
    return 0


if __name__ == "__main__":
    sys.exit(main())
