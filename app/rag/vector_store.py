from pathlib import Path

import chromadb

from app.rag.chunker import Chunk


COLLECTION_NAME = "knowledge_base"


class VectorStore:
    def __init__(self, persist_directory: Path):
        self.client = chromadb.PersistentClient(
            path=str(persist_directory)
        )

        self.collection = self.client.get_or_create_collection(
            name=COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},
        )

    def add_chunks(
        self,
        chunks: list[Chunk],
        embeddings: list[list[float]],
    ) -> None:
        if len(chunks) != len(embeddings):
            raise ValueError(
                "Number of chunks must match number of embeddings"
            )

        self.collection.upsert(
            ids=[
                f"{chunk.document_id}:{chunk.heading}"
                for chunk in chunks
            ],
            embeddings=embeddings,
            documents=[
                chunk.content
                for chunk in chunks
            ],
            metadatas=[
                {
                    "filename": chunk.filename,
                    "document_id": chunk.document_id,
                    "title": chunk.title,
                    "heading": chunk.heading,
                    "status": str(chunk.metadata.get("status", "")),
                    "effective_date": str(
                        chunk.metadata.get("effective_date", "")
                    ),
                    "audience": str(
                        chunk.metadata.get("audience", "")
                    ),
                    "policy_authority": str(
                        chunk.metadata.get("policy_authority", "")
                    ),
                    "supersedes": str(
                        chunk.metadata.get("supersedes", "")
                    ),
                    "superseded_by": str(
                        chunk.metadata.get("superseded_by", "")
                    ),
                    "customer_answering": str(
                        chunk.metadata.get("customer_answering", "")
                    ),
                }
                for chunk in chunks
            ],
        )

    def count(self) -> int:
        return self.collection.count()