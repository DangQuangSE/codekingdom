from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass
from math import log, log1p
from typing import Self

from training.data.answers import History
from training.models.average import SuccessRates


@dataclass(frozen=True)
class TrainedRates:
    questions: SuccessRates
    skills: SuccessRates

    @classmethod
    def learn(cls, histories: Sequence[History]) -> Self:
        return cls(
            questions=SuccessRates(histories, lambda answer: answer.question),
            skills=SuccessRates(histories, lambda answer: answer.skill),
        )


def features_of(history: History, rates: TrainedRates) -> list[list[float]]:
    correct: Counter[str] = Counter()
    wrong: Counter[str] = Counter()
    last_seen: dict[str, int] = {}
    rows = []
    for position, answer in enumerate(history):
        skill = answer.skill
        rows.append(
            [
                log1p(correct[skill]),
                log1p(wrong[skill]),
                log1p(correct.total()),
                log1p(wrong.total()),
                # Dữ liệu không có giờ, nên khoảng cách ôn tập tính bằng số lượt.
                log1p(position - last_seen.get(skill, position)),
                float(skill in last_seen),
                _logit(rates.questions.of(answer.question)),
                _logit(rates.skills.of(skill)),
            ]
        )
        (correct if answer.is_correct else wrong)[skill] += 1
        last_seen[skill] = position
    return rows


def _logit(rate: float) -> float:
    return log(rate / (1 - rate))
