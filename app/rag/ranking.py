from dataclasses import dataclass

from app.rag.retriever import RetrievalResult
from app.rag.source_policy import authority_score


@dataclass
class RankedResult:
    result: RetrievalResult
    authority: int
    combined_score: float


def rank_results(results: list[RetrievalResult]) -> list[RankedResult]:
    ranked = []

    for result in results:
        authority = authority_score(result.metadata)

        combined_score = (
            result.score * 0.7
            + (authority / 8) * 0.3
        )

        ranked.append(
            RankedResult(
                result=result,
                authority=authority,
                combined_score=combined_score,
            )
        )

    return sorted(
        ranked,
        key=lambda item: item.combined_score,
        reverse=True,
    )