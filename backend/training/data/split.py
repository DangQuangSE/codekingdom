from collections.abc import Mapping
from dataclasses import dataclass
from random import Random

from training.data.answers import History


@dataclass(frozen=True)
class Split:
    train: list[History]
    test: list[History]


def split_by_learner(histories: Mapping[str, History], test_share: float, rng: Random) -> Split:
    learners = sorted(histories)
    rng.shuffle(learners)
    test_size = round(len(learners) * test_share)
    return Split(
        train=[histories[learner] for learner in learners[test_size:]],
        test=[histories[learner] for learner in learners[:test_size]],
    )
