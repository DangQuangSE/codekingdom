from collections.abc import Sequence
from typing import Protocol

from training.data.answers import History


class Predictor(Protocol):
    name: str

    def fit(self, histories: Sequence[History]) -> None: ...

    # Dự đoán lượt thứ i chỉ được dùng kết quả của các lượt trước i.
    def predict(self, history: History) -> list[float]: ...
