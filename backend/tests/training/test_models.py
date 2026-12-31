from dataclasses import replace
from random import Random

import pytest
from training.data.split import split_by_learner
from training.evaluation.evaluate import evaluate
from training.models.average import AveragePredictor
from training.models.deep import DeepPredictor
from training.models.elo import EloPredictor
from training.models.logistic import LogisticPredictor

MODELS = [AveragePredictor, EloPredictor, LogisticPredictor, DeepPredictor]


@pytest.fixture(scope="module")
def split(histories):
    return split_by_learner(histories, 0.2, Random(1))


@pytest.mark.parametrize("model", MODELS)
def test_a_prediction_uses_only_earlier_answers(split, model):
    predictor = model()
    predictor.fit(split.train)
    history = split.test[0]
    changed = [
        *history[:20],
        *(replace(answer, is_correct=not answer.is_correct) for answer in history[20:]),
    ]
    assert predictor.predict(changed)[:21] == pytest.approx(predictor.predict(history)[:21])


@pytest.mark.parametrize("model", MODELS)
def test_an_unknown_question_still_gets_a_prediction(split, model):
    predictor = model()
    predictor.fit(split.train)
    [chance] = predictor.predict([replace(split.test[0][0], question="new", skill="new")])
    assert 0 < chance < 1


def test_training_again_gives_the_same_deep_model(split):
    first, second = DeepPredictor(), DeepPredictor()
    first.fit(split.train[:40])
    second.fit(split.train[:40])
    history = split.test[0]
    assert first.predict(history) == pytest.approx(second.predict(history))


def test_models_that_follow_the_learner_beat_the_average(split):
    average, elo, logistic, deep = evaluate(split, [model() for model in MODELS])
    assert elo.auc > average.auc + 0.03
    assert logistic.auc > average.auc + 0.03
    assert deep.auc > average.auc + 0.03
    assert logistic.log_loss < average.log_loss
