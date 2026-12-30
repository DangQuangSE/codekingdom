import sys
from dataclasses import asdict
from random import Random

from training.data.assistments import read_assistments
from training.data.constants import DATA_FILE, SPLIT_SEED, TEST_SHARE
from training.data.split import split_by_learner
from training.evaluation.constants import NO_DATA, SUMMARY, TABLE_HEADER, TABLE_ROW
from training.evaluation.evaluate import evaluate
from training.models.average import AveragePredictor
from training.models.deep import DeepPredictor
from training.models.elo import EloPredictor
from training.models.logistic import LogisticPredictor
from training.models.predictor import Predictor


def main() -> int:
    if not DATA_FILE.exists():
        sys.stderr.write(NO_DATA.format(path=DATA_FILE))
        return 1
    split = split_by_learner(read_assistments(DATA_FILE), TEST_SHARE, Random(SPLIT_SEED))
    predictors: list[Predictor] = [
        AveragePredictor(),
        EloPredictor(),
        LogisticPredictor(),
        DeepPredictor(),
    ]
    scores = evaluate(split, predictors)
    sys.stdout.write(SUMMARY.format(learners=len(split.test), answers=sum(map(len, split.test))))
    sys.stdout.write(TABLE_HEADER)
    for score in scores:
        sys.stdout.write(TABLE_ROW.format(**asdict(score)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
