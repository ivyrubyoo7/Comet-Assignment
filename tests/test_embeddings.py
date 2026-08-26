from sentence_transformers import SentenceTransformer


def test_embedding_generation():
    model = SentenceTransformer("all-MiniLM-L6-v2")

    embedding = model.encode("How long can I return an order?")

    assert len(embedding) > 0