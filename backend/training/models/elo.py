from collections.abc import Sequence

from codekingdom.core.quiz.enums import Difficulty
from codekingdom.oracle.constants import STARTING_DIFFICULTY
from codekingdom.oracle.elo import Ratings, probability, starting_skill, update
from training.data.answers import Answer, History
from training.models.constants import ELO_NAME


class EloPredictor:
    name = ELO_NAME

    def fit(self, histories: Sequence[History]) -> None:
        self._difficulties: dict[str, float] = {}
        for history in histories:
            skills: dict[str, float] = {}
            for answer in history:
                after = update(self._ratings(answer, skills), answer.guess, answer.is_correct)
                skills[answer.skill] = after.skill
                self._difficulties[answer.question] = after.difficulty

    def predict(self, history: History) -> list[float]:
        # Độ khó giữ nguyên, để kết quả không phụ thuộc thứ tự người học trong tập test.
        skills: dict[str, float] = {}
        predictions = []
        for answer in history:
            before = self._ratings(answer, skills)
            predictions.append(probability(before, answer.guess))
            skills[answer.skill] = update(before, answer.guess, answer.is_correct).skill
        return predictions

    def _ratings(self, answer: Answer, skills: dict[str, float]) -> Ratings:
        return Ratings(
            skill=skills.get(answer.skill, starting_skill(skills.values())),
            difficulty=self._difficulties.get(
                answer.question, STARTING_DIFFICULTY[Difficulty.MEDIUM]
            ),
        )
