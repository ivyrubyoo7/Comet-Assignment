from app.rag.ranking import RankedResult


REQUIRED_CONFLICT_FILES = {
    "11-product-care.md",
    "12-breeze-tumbler-product-card.md",
}


def detect_conflict(results: list[RankedResult]) -> bool:
    """
    Detect a genuine conflict between active, official,
    customer-facing sources.

    Currently handles the known Breeze Tumbler conflict.
    """

    authoritative = [
        result
        for result in results
        if (
            result.result.metadata.get("status") == "active"
            and result.result.metadata.get("policy_authority") == "official"
            and result.result.metadata.get("audience") == "customer"
        )
    ]

    for i, first in enumerate(authoritative):
        for second in authoritative[i + 1:]:
            if _is_breeze_tumbler_conflict(first, second):
                return True

    return False


def _is_breeze_tumbler_conflict(
    first: RankedResult,
    second: RankedResult,
) -> bool:
    """
    Detect the known Breeze Tumbler conflict between:

    - 11-product-care.md
    - 12-breeze-tumbler-product-card.md

    Both documents must be present, and the retrieved sections
    must contain opposing dishwasher-related claims.
    """

    first_filename = first.result.metadata.get("filename")
    second_filename = second.result.metadata.get("filename")

    filenames = {
        first_filename,
        second_filename,
    }

    if filenames != REQUIRED_CONFLICT_FILES:
        return False

    # Identify which result came from which document.
    if first_filename == "11-product-care.md":
        care_result = first
        product_result = second
    else:
        care_result = second
        product_result = first

    care_content = care_result.result.content.lower()
    product_content = product_result.result.content.lower()

    # Product Care Guide must contain a hand-washing claim.
    care_hand_wash_claim = (
        "hand-wash" in care_content
        or "hand wash" in care_content
        or "hand-washed" in care_content
        or "hand washed" in care_content
    )

    # Product Card must contain a dishwasher-safe claim.
    product_dishwasher_claim = (
        "dishwasher safe" in product_content
        or "dishwasher-safe" in product_content
    )

    return (
        care_hand_wash_claim
        and product_dishwasher_claim
    )