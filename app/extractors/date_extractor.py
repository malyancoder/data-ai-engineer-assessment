import re
from typing import Any

from app.extractors import create_evidence


def extract_dates(
    text: str,
    source_document: str,
) -> list[dict[str, Any]]:
    """
    Extract numeric dates in year-first and day-first formats.
    Preserve original values and source positions.
    """

    patterns = [
        # Year / Month / Day: 1401/12/10
        r"(?<![0-9۰-۹])"
        r"[0-9۰-۹]{4}[/\-][0-9۰-۹]{1,2}[/\-][0-9۰-۹]{1,2}"
        r"(?![0-9۰-۹])",

        # Day / Month / Year: 20/10/1401 or 19/11/98
        r"(?<![0-9۰-۹])"
        r"[0-9۰-۹]{1,2}[/\-][0-9۰-۹]{1,2}[/\-][0-9۰-۹]{2,4}"
        r"(?![0-9۰-۹])",
    ]

    matches = []

    for pattern in patterns:
        matches.extend(re.finditer(pattern, text))

    matches.sort(key=lambda match: match.start())

    results = []
    seen = set()

    for match in matches:
        value = match.group()

        if (match.start(), match.end()) in seen:
            continue

        seen.add((match.start(), match.end()))

        results.append(
            create_evidence(
                value=value,
                entity_type="date",
                source_document=source_document,
                source_position={
                    "start": match.start(),
                    "end": match.end(),
                },
            )
        )

    return results
