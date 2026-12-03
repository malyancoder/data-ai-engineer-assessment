from typing import Any


def create_evidence(
    value: str,
    entity_type: str,
    source_document: str,
    source_position: dict[str, Any],
) -> dict:
    """
    Create a raw extraction record with source provenance.
    """
    return {
        "value": value,
        "type": entity_type,
        "provenance": {
            "source_document": source_document,
            "source_position": source_position,
        },
    }
