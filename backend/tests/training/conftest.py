import math
from random import Random

import pytest
from training.data.answers import Answer


@pytest.fixture(scope="session")
def histories():
    # Người học mô phỏng: trình độ khác nhau, câu khó dễ khác nhau.
    rng = Random(7)
    difficulty = {f"q{number}": rng.gauss(0, 1) for number in range(40)}

    def learn(learner):
        ability = rng.gauss(0.5, 1.2)
        answers = []
        for _ in range(40):
            question = rng.choice(sorted(difficulty))
            chance = 1 / (1 + math.exp(difficulty[question] - ability))
            skill = f"s{int(question[1:]) % 4}"
            answers.append(Answer(question, skill, rng.random() < chance, 0.0))
        return answers

    return {f"learner-{number}": learn(number) for number in range(300)}
