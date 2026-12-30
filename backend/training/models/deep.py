import copy
from collections.abc import Sequence
from random import Random

import torch
from torch import Tensor, nn
from torch.autograd import backward
from torch.nn.functional import binary_cross_entropy_with_logits

from training.data.answers import History
from training.models.constants import (
    BATCH_SIZE,
    DEEP_NAME,
    DEEP_SEED,
    DROPOUT,
    HIDDEN_SIZE,
    LEARNING_RATE,
    MAX_EPOCHS,
    MAX_TRAINING_LENGTH,
    PATIENCE,
    VALIDATION_SHARE,
)
from training.models.sequences import Batch, cut, number_skills, to_batch


class KnowledgeNetwork(nn.Module):
    def __init__(self, skill_count: int) -> None:
        super().__init__()
        self.before = nn.Embedding(1 + 2 * skill_count, HIDDEN_SIZE)
        self.memory = nn.LSTM(HIDDEN_SIZE, HIDDEN_SIZE, batch_first=True)
        self.dropout = nn.Dropout(DROPOUT)
        self.chances = nn.Linear(HIDDEN_SIZE, skill_count)

    def forward(self, batch: Batch) -> Tensor:
        states, _ = self.memory(self.before(batch.before))
        every_skill: Tensor = self.chances(self.dropout(states))
        return every_skill.gather(2, batch.skills.unsqueeze(2)).squeeze(2)


class DeepPredictor:
    name = DEEP_NAME

    def fit(self, histories: Sequence[History]) -> None:
        torch.manual_seed(DEEP_SEED)
        rng = Random(DEEP_SEED)
        self._numbers = number_skills(histories)
        self._network = KnowledgeNetwork(len(self._numbers) + 1)
        shuffled = list(histories)
        rng.shuffle(shuffled)
        validation_size = max(1, round(len(shuffled) * VALIDATION_SHARE))
        validation = self._batches(shuffled[:validation_size])
        training = list(cut(shuffled[validation_size:], MAX_TRAINING_LENGTH))
        self._train(training, validation, rng)

    def predict(self, history: History) -> list[float]:
        self._network.eval()
        with torch.no_grad():
            chances = torch.sigmoid(self._network(to_batch([history], self._numbers)))
        return [float(chance) for chance in chances[0]]

    def _train(self, training: list[History], validation: list[Batch], rng: Random) -> None:
        optimizer = torch.optim.Adam(self._network.parameters(), lr=LEARNING_RATE)
        best_loss, best_weights, waited = float("inf"), self._network.state_dict(), 0
        for _ in range(MAX_EPOCHS):
            rng.shuffle(training)
            self._network.train()
            for batch in self._batches(training):
                optimizer.zero_grad()
                backward(_loss(self._network, batch))
                optimizer.step()
            loss = self._validation_loss(validation)
            waited += 1
            if loss < best_loss:
                best_loss, waited = loss, 0
                best_weights = copy.deepcopy(self._network.state_dict())
            if waited == PATIENCE:
                break
        self._network.load_state_dict(best_weights)

    def _batches(self, histories: Sequence[History]) -> list[Batch]:
        return [
            to_batch(histories[start : start + BATCH_SIZE], self._numbers)
            for start in range(0, len(histories), BATCH_SIZE)
        ]

    def _validation_loss(self, batches: Sequence[Batch]) -> float:
        self._network.eval()
        with torch.no_grad():
            answers = sum(int(batch.is_real.sum()) for batch in batches)
            total = sum(
                float(_loss(self._network, batch)) * int(batch.is_real.sum()) for batch in batches
            )
        return total / answers


def _loss(network: KnowledgeNetwork, batch: Batch) -> Tensor:
    predicted: Tensor = network(batch)
    return binary_cross_entropy_with_logits(predicted[batch.is_real], batch.outcomes[batch.is_real])
