from dataclasses import dataclass
from pathlib import Path

import yaml


@dataclass
class Document:
    filename: str
    metadata: dict
    content: str


def load_document(path: Path) -> Document:
    text = path.read_text(encoding="utf-8")

    if not text.startswith("---"):
        raise ValueError(f"Missing front matter: {path.name}")

    parts = text.split("---", 2)

    if len(parts) != 3:
        raise ValueError(f"Invalid front matter: {path.name}")

    metadata = yaml.safe_load(parts[1]) or {}
    content = parts[2].strip()

    return Document(
        filename=path.name,
        metadata=metadata,
        content=content,
    )


def load_knowledge_base(directory: Path) -> list[Document]:
    documents = []

    for path in sorted(directory.glob("*.md")):
        documents.append(load_document(path))

    return documents