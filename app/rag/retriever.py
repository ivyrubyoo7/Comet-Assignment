from dataclasses import dataclass

from app.rag.embeddings import EmbeddingService
from app.rag.vector_store import VectorStore


@dataclass
class RetrievalResult:
    content: str
    metadata: dict
    score: float


class Retriever:
    def __init__(
        self,
        vector_store: VectorStore,
        embedding_service: EmbeddingService,
    ):
        self.vector_store = vector_store
        self.embedding_service = embedding_service

    def retrieve(
        self,
        query: str,
        top_k: int = 5,
    ) -> list[RetrievalResult]:
        query_embedding = self.embedding_service.embed(query)

        results = self.vector_store.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
        )

        documents = results["documents"][0]
        metadatas = results["metadatas"][0]
        distances = results["distances"][0]

        return [
            RetrievalResult(
                content=document,
                metadata=metadata,
                score=1 - distance,
            )
            for document, metadata, distance in zip(
                documents,
                metadatas,
                distances,
            )
        ]