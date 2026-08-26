from pathlib import Path

from app.rag.document_loader import load_knowledge_base


KNOWLEDGE_BASE = Path("knowledge-base")


def test_load_knowledge_base():
    documents = load_knowledge_base(KNOWLEDGE_BASE)

    assert len(documents) == 14


def test_document_metadata():
    documents = load_knowledge_base(KNOWLEDGE_BASE)

    current_returns = next(
        doc for doc in documents
        if doc.filename == "01-returns-policy-current.md"
    )

    assert current_returns.metadata["document_id"] == "RET-2026-01"
    assert current_returns.metadata["status"] == "active"
    assert current_returns.metadata["policy_authority"] == "official"


def test_document_content_is_preserved():
    documents = load_knowledge_base(KNOWLEDGE_BASE)

    current_returns = next(
        doc for doc in documents
        if doc.filename == "01-returns-policy-current.md"
    )

    assert "# Returns Policy" in current_returns.content
    assert "30 calendar days" in current_returns.content    