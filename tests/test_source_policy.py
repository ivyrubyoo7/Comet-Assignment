from app.rag.source_policy import (
    authority_score,
    is_customer_authoritative,
)


def test_current_official_customer_policy_is_authoritative():
    metadata = {
        "status": "active",
        "policy_authority": "official",
        "audience": "customer",
    }

    assert is_customer_authoritative(metadata)
    assert authority_score(metadata) == 8


def test_superseded_policy_is_not_authoritative():
    metadata = {
        "status": "superseded",
        "policy_authority": "official",
        "audience": "customer",
    }

    assert not is_customer_authoritative(metadata)
    assert authority_score(metadata) == -1


def test_unapproved_migration_notes_are_not_authoritative():
    metadata = {
        "status": "draft",
        "policy_authority": "none",
        "audience": "internal",
        "customer_answering": False,
    }

    assert not is_customer_authoritative(metadata)
    assert authority_score(metadata) == -16 