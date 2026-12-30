from collections.abc import Iterator, Sequence
from dataclasses import dataclass

from codekingdom.core.quiz.enums import Difficulty
from codekingdom.core.skills.constants import TOPIC_OF
from codekingdom.core.skills.enums import Topic
from codekingdom.services.content.question_records import QuestionRecord
from generator.guessing.constants import TOTAL_NAME


@dataclass(frozen=True)
class GroupScore:
    name: str
    questions: int
    right_share: float


def score_groups(scores: Sequence[tuple[QuestionRecord, float]]) -> Iterator[GroupScore]:
    for topic in Topic:
        yield from _score(topic, [share for record, share in scores if _topic(record) is topic])
    for difficulty in Difficulty:
        yield from _score(
            difficulty, [share for record, share in scores if record.difficulty is difficulty]
        )
    yield from _score(TOTAL_NAME, [share for _, share in scores])


def _score(name: str, shares: Sequence[float]) -> Iterator[GroupScore]:
    if shares:
        yield GroupScore(name, len(shares), sum(shares) / len(shares))


def _topic(record: QuestionRecord) -> Topic:
    return TOPIC_OF[record.skill]
