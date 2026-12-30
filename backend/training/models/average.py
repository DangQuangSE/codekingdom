from collections import Counter
from collections.abc import Callable, Sequence

from training.data.answers import Answer, History
from training.models.constants import AVERAGE_NAME, PRIOR_ANSWERS


class SuccessRates:
    def __init__(self, histories: Sequence[History], key: Callable[[Answer], str]) -> None:
        self._total: Counter[str] = Counter()
        self._correct: Counter[str] = Counter()
        for history in histories:
            for answer in history:
                self._total[key(answer)] += 1
                self._correct[key(answer)] += answer.is_correct
        self._overall = self._correct.total() / self._total.total()

    def of(self, key: str) -> float:
        weighted = self._correct[key] + PRIOR_ANSWERS * self._overall
        return weighted / (self._total[key] + PRIOR_ANSWERS)


class AveragePredictor:
    name = AVERAGE_NAME

    def fit(self, histories: Sequence[History]) -> None:
        self._rates = SuccessRates(histories, lambda answer: answer.question)

    def predict(self, history: History) -> list[float]:
        return [self._rates.of(answer.question) for answer in history]
