from app.rag.ranking import rank_results
from app.rag.retriever import RetrievalResult


def make_result(filename, score, status, authority, audience="customer"):
    return RetrievalResult(
        content="test content",
        metadata={
            "filename": filename,
            "status": status,
            "policy_authority": authority,
            "audience": audience,
        },
        score=score,
    )


def test_authoritative_source_can_outrank_superseded_source():
    results = [
        make_result(
            "02-returns-policy-legacy.md",
            0.90,
            "superseded",
            "official",
        ),
        make_result(
            "01-returns-policy-current.md",
            0.80,
            "active",
            "official",
        ),
    ]

    ranked = rank_results(results)

    assert (
        ranked[0].result.metadata["filename"]
        == "01-returns-policy-current.md"
    )


def test_ranking_preserves_all_results():
    results = [
        make_result("a.md", 0.8, "active", "official"),
        make_result("b.md", 0.7, "superseded", "official"),
        make_result("c.md", 0.6, "draft", "none", "internal"),
    ]

    ranked = rank_results(results)

    assert len(ranked) == 3


def test_results_are_sorted_by_combined_score():
    results = [
        make_result("low.md", 0.5, "active", "official"),
        make_result("high.md", 0.9, "active", "official"),
    ]

    ranked = rank_results(results)

    assert ranked[0].combined_score >= ranked[1].combined_score