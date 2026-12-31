from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

from training.data.split import Split
from training.evaluation.metrics import auc, log_loss
from training.models.predictor import Predictor


@dataclass(frozen=True)
class Score:
    name: str
    auc: float
    log_loss: float


def evaluate(split: Split, predictors: Sequence[Predictor]) -> list[Score]:
    outcomes = np.array([answer.is_correct for history in split.test for answer in history])
    scores = []
    for predictor in predictors:
        predictor.fit(split.train)
        predictions = np.concatenate([predictor.predict(history) for history in split.test])
        scores.append(
            Score(predictor.name, auc(outcomes, predictions), log_loss(outcomes, predictions))
        )
    return scores
