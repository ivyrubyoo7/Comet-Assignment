def authority_score(metadata: dict) -> int:
    score = 0

    if metadata.get("status") == "active":
        score += 3

    if metadata.get("policy_authority") == "official":
        score += 3

    if metadata.get("audience") == "customer":
        score += 2

    if metadata.get("status") == "superseded":
        score -= 6

    if metadata.get("status") == "draft":
        score -= 6

    if metadata.get("policy_authority") == "none":
        score -= 6

    if metadata.get("customer_answering") is False:
        score -= 4

    return score

#==================================================================

def is_customer_authoritative(metadata: dict) -> bool:
    return (
        metadata.get("status") == "active"
        and metadata.get("policy_authority") == "official"
        and metadata.get("audience") == "customer"
    )