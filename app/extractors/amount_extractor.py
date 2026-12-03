import re
from typing import Any

from app.extractors import create_evidence


def normalize_for_matching(text: str) -> str:
    """Normalize Arabic and Persian characters without changing offsets."""
    return (
        text
        .replace("ي", "ی")
        .replace("ك", "ک")
        .replace("ۀ", "ه")
        .replace("ة", "ه")
    )


def extract_amounts(
    text: str,
    source_document: str,
) -> list[dict[str, Any]]:
    """Extract amounts and preserve their original text and positions."""

    normalized = normalize_for_matching(text)

    pattern = (
        r"(?<![0-9۰-۹])"
        r"(?P<number>[0-9۰-۹][0-9۰-۹,،٬]*)"
        r"\s*"
        r"(?P<unit>میلیارد\s+ریال|میلیون\s+ریال|هزار\s+ریال|ریال|تومان|درصد|٪|%|سهم)"
        r"(?![\u0600-\u06FF])"
    )

    results = []

    for match in re.finditer(pattern, normalized):
        results.append(
            create_evidence(
                value=text[match.start():match.end()].strip(),
                entity_type="amount",
                source_document=source_document,
                source_position={
                    "start": match.start(),
                    "end": match.end(),
                    "unit": match.group("unit"),
                },
            )
        )

    return results
