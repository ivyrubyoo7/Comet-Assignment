import re
from dataclasses import dataclass

from app.rag.document_loader import Document


@dataclass
class Chunk:
    filename: str
    document_id: str
    title: str
    heading: str
    content: str
    metadata: dict


def chunk_document(document: Document) -> list[Chunk]:
    sections = re.split(
    r"(?m)^(?=## )",
    document.content,
)

    chunks = []

    for section in sections:
        section = section.strip()

        if not section:
            continue

        lines = section.splitlines()
        heading = lines[0].strip()

        # Ignore the document-level "# Title" section.
        if not heading.startswith("## "):
            continue

        chunks.append(
            Chunk(
                filename=document.filename,
                document_id=document.metadata["document_id"],
                title=document.metadata["title"],
                heading=heading,
                content=section,
                metadata=document.metadata.copy(),
            )
        )

    return chunks


def chunk_documents(documents: list[Document]) -> list[Chunk]:
    chunks = []

    for document in documents:
        chunks.extend(chunk_document(document))

    return chunks