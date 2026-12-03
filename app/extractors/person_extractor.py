import re
from typing import Any

from app.extractors import create_evidence
from app.extractors.organisation_extractor import normalize_text


def extract_people(
    text: str,
    source_document: str,
) -> list[dict[str, Any]]:
    """Extract people with explicit 10-digit national codes."""

    normalized = normalize_text(text)
    results = []
    seen_codes = set()

    pattern = (
        r"(?P<name>[\u0600-\u06FF\s‌]{3,100}?)"
        r"\s+(?:با\s+)?"
        r"(?:کد\s*ملی|شماره\s*ملی)"
        r"\s*[:：]?\s*"
        r"(?<![0-9۰-۹])(?P<code>[0-9۰-۹]{10})(?![0-9۰-۹])"
    )

    for match in re.finditer(pattern, normalized):
        code = match.group("code")

        if code in seen_codes:
            continue

        name = match.group("name").strip()

        # Remove text belonging to the previous person's role.
        if " و " in name:
            name = name.rsplit(" و ", 1)[-1].strip()

        name = re.sub(r"^(?:آقای|خانم)\s+", "", name)
        name = re.sub(r"\s+(?:به|با)$", "", name)
        name = " ".join(name.split()[-4:]).strip()

        if not name:
            continue

        start = match.start("name")
        original_name = text[start:match.end("name")].strip()

        if " و " in original_name:
            original_name = original_name.rsplit(" و ", 1)[-1].strip()

        original_name = re.sub(
            r"^(?:آقای|خانم)\s+", "", original_name
        )
        original_name = re.sub(r"\s+(?:به|با)$", "", original_name)
        original_name = " ".join(original_name.split()[-4:]).strip()

        seen_codes.add(code)

        results.append(
            create_evidence(
                value=original_name,
                entity_type="person",
                source_document=source_document,
                source_position={
                    "start": start,
                    "end": match.end("name"),
                    "national_code": code,
                },
            )
        )

    return results
