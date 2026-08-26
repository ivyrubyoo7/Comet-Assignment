from pathlib import Path

from app.rag.chunker import chunk_documents
from app.rag.document_loader import load_knowledge_base


KNOWLEDGE_BASE = Path("knowledge-base")


def test_chunking_creates_chunks():
    documents = load_knowledge_base(KNOWLEDGE_BASE)
    chunks = chunk_documents(documents)

    assert len(chunks) > 14


def test_chunk_preserves_source_metadata():
    documents = load_knowledge_base(KNOWLEDGE_BASE)
    chunks = chunk_documents(documents)

    returns_chunk = next(
        chunk
        for chunk in chunks
        if chunk.filename == "01-returns-policy-current.md"
        and chunk.heading == "## Standard return window"
    )

    assert returns_chunk.document_id == "RET-2026-01"
    assert returns_chunk.title == "Returns Policy"
    assert returns_chunk.metadata["status"] == "active"
    assert "30 calendar days" in returns_chunk.content


def test_legacy_chunk_preserves_superseded_status():
    documents = load_knowledge_base(KNOWLEDGE_BASE)
    chunks = chunk_documents(documents)

    legacy_chunk = next(
        chunk
        for chunk in chunks
        if chunk.filename == "02-returns-policy-legacy.md"
    )

    assert legacy_chunk.metadata["status"] == "superseded"