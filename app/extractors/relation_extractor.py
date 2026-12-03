import re
from typing import Any

from app.extractors import create_evidence
from app.extractors.organisation_extractor import normalize_text


def extract_relations(
    text: str,
    source_document: str,
) -> list[dict[str, Any]]:

    normalized = normalize_text(text)
    results = []
    seen = set()

    patterns = [
        # Format 1: representative organisation before role
        (
            r"(?P<person>[\u0600-\u06FF\s‌]{3,80}?)"
            r"\s+با\s+کد\s*ملی\s*"
            r"(?P<code>[0-9۰-۹]{10})"
            r"\s+نماینده\s+"
            r"(?P<organisation>.+?)"
            r"\s+به\s+سمت\s+"
            r"(?P<role>.+?)"
            r"(?=\s+و\s+[\u0600-\u06FF\s‌]{3,80}?"
            r"\s+با\s+کد\s*ملی|\s+انتخاب\s+گردیدند|$)",
        ),

        # Format 2: role before representative organisation
        (
            r"(?P<person>[\u0600-\u06FF\s‌]{3,80}?)"
            r"\s+کد\s*ملی\s*"
            r"(?P<code>[0-9۰-۹]{10})"
            r"\s+به\s+سمت\s+"
            r"(?P<role>.+?)"
            r"\s+به\s+نمایندگی\s+(?:از\s+)?"
            r"(?P<organisation>.+?)"
            r"\s+(?:شماره\s*ملی|شناسه\s*ملی)",
        ),
    ]

    for (pattern,) in patterns: 
        for match in re.finditer(pattern, normalized):
            code = match.group("code")
            organisation = match.group("organisation").strip()
            role = match.group("role").strip()

            key = (code, organisation, role)

            if key in seen:
                continue

            seen.add(key)

            results.append(
                create_evidence(
                    value=match.group().strip(),
                    entity_type="relation",
                    source_document=source_document,
                    source_position={
                        "start": match.start(),
                        "end": match.end(),
                        "person_code": code,
                        "organisation": organisation,
                        "role": role,
                        "relation_type": "represented_by",
                    },
                )
            )

    return results
