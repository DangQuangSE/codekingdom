from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass

import torch
from torch import Tensor
from torch.nn.utils.rnn import pad_sequence

from training.data.answers import History

UNKNOWN_SKILL = 0
FIRST_STEP = 0


@dataclass(frozen=True)
class Batch:
    # `before` ở bước i là kỹ năng và kết quả của lượt i - 1, nên model không thấy đáp án sắp đoán.
    before: Tensor
    skills: Tensor
    outcomes: Tensor
    is_real: Tensor


def number_skills(histories: Sequence[History]) -> dict[str, int]:
    names = sorted({answer.skill for history in histories for answer in history})
    return {name: number for number, name in enumerate(names, start=UNKNOWN_SKILL + 1)}


def cut(histories: Sequence[History], length: int) -> Iterator[History]:
    for history in histories:
        for start in range(0, len(history), length):
            yield history[start : start + length]


def to_batch(histories: Sequence[History], numbers: Mapping[str, int]) -> Batch:
    before, skills, outcomes = [], [], []
    for history in histories:
        known = [numbers.get(answer.skill, UNKNOWN_SKILL) for answer in history]
        results = [int(answer.is_correct) for answer in history]
        # Mỗi cặp kỹ năng và kết quả là một số riêng, chừa số 0 cho bước đầu tiên.
        pairs = [1 + 2 * skill + result for skill, result in zip(known, results, strict=True)]
        before.append(torch.tensor([FIRST_STEP, *pairs[:-1]]))
        skills.append(torch.tensor(known))
        outcomes.append(torch.tensor(results, dtype=torch.float32))
    is_real = [torch.ones(len(history), dtype=torch.bool) for history in histories]
    return Batch(
        *(pad_sequence(rows, batch_first=True) for rows in (before, skills, outcomes, is_real))
    )
