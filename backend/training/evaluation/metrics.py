import numpy as np
from numpy.typing import NDArray

from training.evaluation.constants import SMALLEST_PROBABILITY


def auc(outcomes: NDArray[np.bool_], predictions: NDArray[np.float64]) -> float:
    # Dự đoán bằng nhau nhận hạng trung bình, nên model luôn đoán một số có AUC đúng 0,5.
    _, group, sizes = np.unique(predictions, return_inverse=True, return_counts=True)
    ranks = (np.cumsum(sizes) - (sizes - 1) / 2)[group]
    positives = int(outcomes.sum())
    negatives = len(outcomes) - positives
    lowest_sum = positives * (positives + 1) / 2
    return float((ranks[outcomes].sum() - lowest_sum) / (positives * negatives))


def log_loss(outcomes: NDArray[np.bool_], predictions: NDArray[np.float64]) -> float:
    safe = np.clip(predictions, SMALLEST_PROBABILITY, 1 - SMALLEST_PROBABILITY)
    return float(-np.log(np.where(outcomes, safe, 1 - safe)).mean())
