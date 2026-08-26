from app.rag.embeddings import EmbeddingService


def test_embed_returns_vector():
    service = EmbeddingService()

    vector = service.embed("How long can I return an order?")

    assert isinstance(vector, list)
    assert len(vector) > 0


def test_embed_many_returns_matching_vectors():
    service = EmbeddingService()

    texts = [
        "How long can I return an order?",
        "Do you ship to Canada?",
    ]

    vectors = service.embed_many(texts)

    assert len(vectors) == 2
    assert all(isinstance(vector, list) for vector in vectors)
    assert all(len(vector) > 0 for vector in vectors)