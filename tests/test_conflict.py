from app.rag.conflict import detect_conflict
from app.rag.ranking import RankedResult
from app.rag.retriever import RetrievalResult


def make_result(filename, content):
    result = RetrievalResult(
        content=content,
        metadata={
            "filename": filename,
            "status": "active",
            "policy_authority": "official",
            "audience": "customer",
        },
        score=0.9,
    )

    return RankedResult(
        result=result,
        authority=8,
        combined_score=1.0,
    )


def test_detects_breeze_tumbler_conflict():
    results = [
        make_result(
            "11-product-care.md",
            "The stainless-steel body should be hand-washed.",
        ),
        make_result(
            "12-breeze-tumbler-product-card.md",
            "All components are dishwasher safe.",
        ),
    ]

    assert detect_conflict(results)


def test_does_not_flag_unrelated_sources():
    results = [
        make_result(
            "11-product-care.md",
            "The stainless-steel body should be hand-washed.",
        ),
        make_result(
            "07-warranty.md",
            "Drinkware has a one-year warranty.",
        ),
    ]

    assert not detect_conflict(results)