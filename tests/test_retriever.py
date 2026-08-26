from pathlib import Path

from app.rag.chunker import chunk_documents
from app.rag.document_loader import load_knowledge_base
from app.rag.embeddings import EmbeddingService
from app.rag.retriever import Retriever
from app.rag.vector_store import VectorStore


def build_retriever(tmp_path):
    documents = load_knowledge_base(Path("knowledge-base"))
    chunks = chunk_documents(documents)

    embedding_service = EmbeddingService()

    embeddings = embedding_service.embed_many(
        [chunk.content for chunk in chunks]
    )

    store = VectorStore(tmp_path / "chroma_db")
    store.add_chunks(chunks, embeddings)

    return Retriever(store, embedding_service)


def test_retrieves_return_policy(tmp_path):
    retriever = build_retriever(tmp_path)

    results = retriever.retrieve(
        "How long does a regular customer have to return an unused backpack?"
    )

    assert len(results) > 0

    filenames = [result.metadata["filename"] for result in results]

    assert "01-returns-policy-current.md" in filenames


def test_retrieves_canada_shipping(tmp_path):
    retriever = build_retriever(tmp_path)

    results = retriever.retrieve(
        "Do you ship to Canada and how long does delivery take?"
    )

    assert len(results) > 0

    filenames = [result.metadata["filename"] for result in results]

    assert "06-international-shipping.md" in filenames


def test_retrieval_contains_scores(tmp_path):
    retriever = build_retriever(tmp_path)

    results = retriever.retrieve(
        "What is the warranty period for bags?"
    )

    assert len(results) > 0

    for result in results:
        assert isinstance(result.score, float)