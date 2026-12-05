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
        r"(?P<name>[\u0600-\u06FF\s‌،,]{3,100}?)"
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

        # Keep only the text after the last previous-person separator.
        if " و " in name:
            name = name.rsplit(" و ", 1)[-1].strip()

        # Remove common titles and leading punctuation.
        # Remove preceding text and punctuation.
        name = re.sub(r"^.*[،,]\s*", "", name)
        name = re.sub(r"^[،,\s]+", "", name)

        # Remove common person titles.
        name = re.sub(
            r"^(?:آقایان|آقای|خانم‌ها|خانم)\s*",
            "",
            name,
        )

        # Remove common job and organisational prefixes.
        name = re.sub(
            r"^(?:(?:مدیرعامل|رئیس|رییس|نایب‌رئیس|"
            r"نایب رئیس|عضو|دبیر)\s+)+",
            "",
            name,
        )

        name = re.sub(
            r"^(?:شرکت|موسسه|مؤسسه)\s+",
            "",
            name,
        )

        name = re.sub(r"\s+(?:به|با)$", "", name)
        name = " ".join(name.split()[-4:]).strip()

        if not name:
            continue

        # Locate the cleaned name inside the normalized source text.
        name_start = match.start("name")
        cleaned_start = normalized.find(
            name,
            name_start,
            match.end("name"),
        )

        if cleaned_start == -1:
            continue

        name_end = cleaned_start + len(name)

        # Use the same positions in the original text.
        original_name = text[cleaned_start:name_end].strip()

        seen_codes.add(code)

        results.append(
            create_evidence(
                value=original_name,
                entity_type="person",
                source_document=source_document,
                source_position={
                    "start": cleaned_start,
                    "end": name_end,
                    "national_code": code,
                },
            )
        )

    return results
