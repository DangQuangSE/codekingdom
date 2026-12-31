import numpy as np
from generator.documents.chunks import Chunk
from generator.retrieval.constants import TOPIC_FILE
from generator.retrieval.index import build_index, search
from generator.retrieval.topics import read_topics

from codekingdom.core.skills.enums import Skill

WORDS = ("join", "null", "yield")


class WordEmbedder:
    def embed(self, texts):
        counts = np.array([[text.count(word) for word in WORDS] for text in texts], dtype=float)
        return counts / np.maximum(np.linalg.norm(counts, axis=1, keepdims=True), 1)


def chunk(title, text):
    return Chunk(f"https://example.com/#{title}", title, text)


CHUNKS = [chunk("a", "null join null null"), chunk("b", "yield"), chunk("c", "null null")]


def test_the_closest_passages_come_first():
    embedder = WordEmbedder()
    found = search(build_index(CHUNKS, embedder), "null", 2, embedder)
    assert [result.chunk.title for result in found] == ["c", "a"]
    assert found[0].score > found[1].score


def test_the_title_counts_too():
    embedder = WordEmbedder()
    index = build_index([*CHUNKS, chunk("yield join", "")], embedder)
    assert search(index, "yield join", 1, embedder)[0].chunk.title == "yield join"


def test_every_skill_has_topics():
    asked = read_topics(TOPIC_FILE)
    assert [skills.skill for skills in asked] == list(Skill)
