import numpy as np
from generator.llm.constants import EMBEDDING_BATCH
from generator.llm.embedding import LocalEmbedder


def test_vectors_have_length_one(server):
    server.reply = (200, {"embeddings": [[3, 4], [0, 2]]})
    vectors = LocalEmbedder(server.url, "some-model").embed(["a", "b"])
    np.testing.assert_allclose(vectors, [[0.6, 0.8], [0, 1]])
    assert server.received == [{"model": "some-model", "input": ["a", "b"]}]


def test_many_texts_are_sent_in_batches(server):
    server.reply = (200, {"embeddings": [[1.0]] * EMBEDDING_BATCH})
    vectors = LocalEmbedder(server.url).embed(["text"] * EMBEDDING_BATCH * 2)
    assert len(vectors) == EMBEDDING_BATCH * 2
    assert len(server.received) == 2
