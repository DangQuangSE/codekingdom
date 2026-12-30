from collections.abc import Sequence

import numpy as np
from numpy.typing import NDArray

from training.data.answers import History
from training.models.constants import FOLDS, LOGISTIC_NAME, MAX_STEPS, RIDGE, TOLERANCE
from training.models.features import TrainedRates, features_of

Floats = NDArray[np.float64]


class LogisticPredictor:
    name = LOGISTIC_NAME

    def fit(self, histories: Sequence[History]) -> None:
        rows: list[list[float]] = []
        outcomes: list[float] = []
        for fold in range(FOLDS):
            # Tỷ lệ đúng của câu lấy từ người học khác, nếu không thì đặc trưng đã chứa đáp án.
            others = [history for i, history in enumerate(histories) if i % FOLDS != fold]
            rates = TrainedRates.learn(others)
            for history in histories[fold::FOLDS]:
                rows += features_of(history, rates)
                outcomes += [float(answer.is_correct) for answer in history]
        table = np.array(rows)
        self._mean = table.mean(axis=0)
        self._scale = np.where(table.std(axis=0) > 0, table.std(axis=0), 1.0)
        self._weights = fit_weights(self._prepare(table), np.array(outcomes))
        self._rates = TrainedRates.learn(histories)

    def predict(self, history: History) -> list[float]:
        table = self._prepare(np.array(features_of(history, self._rates)))
        return [float(value) for value in _sigmoid(table @ self._weights)]

    def _prepare(self, table: Floats) -> Floats:
        return np.column_stack([np.ones(len(table)), (table - self._mean) / self._scale])


def fit_weights(table: Floats, outcomes: Floats) -> Floats:
    penalty = RIDGE * np.eye(table.shape[1])
    # Không phạt hệ số tự do, vì nó chỉ là tỷ lệ đúng chung.
    penalty[0, 0] = 0.0
    weights = np.zeros(table.shape[1])
    for _ in range(MAX_STEPS):
        predicted = _sigmoid(table @ weights)
        gradient = table.T @ (outcomes - predicted) - penalty @ weights
        curvature = (table * (predicted * (1 - predicted))[:, None]).T @ table + penalty
        step = np.linalg.solve(curvature, gradient)
        weights += step
        if np.abs(step).max() < TOLERANCE:
            break
    return weights


def _sigmoid(values: Floats) -> Floats:
    return np.asarray(1 / (1 + np.exp(-values)), dtype=np.float64)
