from pathlib import Path

from app.rag.chunker import chunk_documents
from app.rag.conflict import detect_conflict
from app.rag.document_loader import load_knowledge_base
from app.rag.embeddings import EmbeddingService
from app.rag.ranking import rank_results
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


def test_breeze_tumbler_conflict_is_retrieved(tmp_path):
    retriever = build_retriever(tmp_path)

    results = retriever.retrieve(
        "Can I put the entire Breeze Tumbler in the dishwasher?",
        top_k=8,
    )

    ranked = rank_results(results)

    filenames = {
        item.result.metadata["filename"]
        for item in ranked
    }

    assert "11-product-care.md" in filenames
    assert "12-breeze-tumbler-product-card.md" in filenames

    assert detect_conflict(ranked)