from collections.abc import Sequence
from typing import Protocol

import numpy as np
from numpy.typing import NDArray
from pydantic import BaseModel

from generator.llm.constants import EMBED_URL, EMBEDDING_BATCH, EMBEDDING_MODEL
from generator.llm.server import post

Vectors = NDArray[np.float64]


class Embedder(Protocol):
    def embed(self, texts: Sequence[str]) -> Vectors:
        """Mỗi dòng là vector độ dài 1 của một văn bản."""
        ...


class _Reply(BaseModel):
    embeddings: list[list[float]]


class LocalEmbedder:
    def __init__(self, url: str = EMBED_URL, name: str = EMBEDDING_MODEL) -> None:
        self._url = url
        self._name = name

    def embed(self, texts: Sequence[str]) -> Vectors:
        rows: list[list[float]] = []
        for start in range(0, len(texts), EMBEDDING_BATCH):
            batch = list(texts[start : start + EMBEDDING_BATCH])
            content = post(self._url, {"model": self._name, "input": batch})
            rows += _Reply.model_validate_json(content).embeddings
        vectors = np.array(rows, dtype=np.float64)
        lengths = np.linalg.norm(vectors, axis=1, keepdims=True)
        scaled: Vectors = vectors / lengths
        return scaled
