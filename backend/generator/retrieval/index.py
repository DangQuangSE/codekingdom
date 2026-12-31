from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

from generator.documents.chunks import Chunk
from generator.llm.embedding import Embedder, Vectors
from generator.retrieval.constants import QUERY


@dataclass(frozen=True)
class Found:
    chunk: Chunk
    score: float


@dataclass(frozen=True)
class SearchIndex:
    chunks: Sequence[Chunk]
    vectors: Vectors


def build_index(chunks: Sequence[Chunk], embedder: Embedder) -> SearchIndex:
    vectors = embedder.embed([f"{chunk.title}\n{chunk.text}" for chunk in chunks])
    return SearchIndex(chunks, vectors)


def search(index: SearchIndex, topic: str, count: int, embedder: Embedder) -> list[Found]:
    # Các vector dài 1 nên tích vô hướng chính là độ giống nhau cosine.
    scores = index.vectors @ embedder.embed([QUERY.format(topic=topic)])[0]
    best = np.argsort(-scores, kind="stable")[:count]
    return [Found(index.chunks[position], float(scores[position])) for position in best]
