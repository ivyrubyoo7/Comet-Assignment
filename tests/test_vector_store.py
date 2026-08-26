from pathlib import Path

from app.rag.chunker import chunk_documents
from app.rag.document_loader import load_knowledge_base
from app.rag.embeddings import EmbeddingService
from app.rag.vector_store import VectorStore


def test_chunks_can_be_indexed(tmp_path):
    documents = load_knowledge_base(Path("knowledge-base"))
    chunks = chunk_documents(documents)

    embedding_service = EmbeddingService()
    embeddings = embedding_service.embed_many(
        [chunk.content for chunk in chunks]
    )

    store = VectorStore(tmp_path / "chroma_db")
    store.add_chunks(chunks, embeddings)

    assert store.count() == len(chunks)