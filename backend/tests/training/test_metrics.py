import numpy as np
import pytest
from training.evaluation.metrics import auc, log_loss


@pytest.mark.parametrize(
    ("predictions", "expected"),
    [
        ([0.1, 0.4, 0.35, 0.8], 0.75),
        ([0.1, 0.2, 0.8, 0.9], 1.0),
        ([0.9, 0.8, 0.2, 0.1], 0.0),
        ([0.5, 0.5, 0.5, 0.5], 0.5),
        ([0.1, 0.5, 0.5, 0.8], 0.875),
    ],
)
def test_auc(predictions, expected):
    assert auc(np.array([False, False, True, True]), np.array(predictions)) == expected


def test_log_loss():
    outcomes = np.array([True, False])
    assert log_loss(outcomes, np.array([0.5, 0.5])) == pytest.approx(np.log(2))
    assert np.isfinite(log_loss(outcomes, np.array([0.0, 1.0])))
