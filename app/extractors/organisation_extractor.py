import re
from typing import Any

from app.extractors import create_evidence


def normalize_text(text: str) -> str:
    """Normalize Persian and Arabic characters for matching."""
    replacements = {
        "ي": "ی",
        "ك": "ک",
        "ۀ": "ه",
        "ة": "ه",
        "\u200c": " ",
    }

    for old, new in replacements.items():
        text = text.replace(old, new)

    return text


def extract_organisations(
    text: str,
    source_document: str,
) -> list[dict[str, Any]]:
    """
    Extract main, represented and explicitly named organisations.
    Preserve original values and source positions.
    """
    normalized = normalize_text(text)
    results = []
    seen = set()

    patterns = [
        (
            "main",
            r"(?m)^\s*(?:آگهی\s+تغییرات\s+)?"
            r"(?P<value>شرکت\s+.{2,100}?)"
            r"\s+(?:شرکت\s+سهامی|سهامی\s+خاص|سهامی\s+عام)"
            r".{0,100}?"
            r"(?:شناسه\s*ملی)\s*[:：]?\s*"
            r"(?P<id>[0-9۰-۹]{11})",
        ),
        (
            "represented",
            r"به\s+نمایندگی\s+(?:از\s+)?"
            r"(?P<value>.+?)"
            r"\s+(?:به\s+)?(?:شناسه|شماره)\s*ملی\s*"
            r"(?P<id>[0-9۰-۹]{11})",
        ),
        (
            "representative",
            r"نماینده\s+"
            r"(?P<value>.+?)"
            r"\s+به\s+سمت",
        ),
        (
            "identified",
            r"(?P<value>(?:شرکت|مؤسسه|موسسه|بانک)\s+"
            r"(?:(?!(?:شرکت|مؤسسه|موسسه|بانک)\s).){2,100}?)" 
            r"\s+(?:به\s+شناسه\s*ملی|شماره\s*ملی|ش\s*م)\s*"              
            r"(?P<id>[0-9۰-۹]{11})",
        ),

    ]
    for relation, pattern in patterns:
        for match in re.finditer(pattern, normalized):
            start = match.start("value")
            end = match.end("value")

            original_value = text[start:end].strip()
            national_id = match.groupdict().get("id")

            key = (original_value, national_id)

            if key in seen:
                continue

            seen.add(key)

            results.append(
                create_evidence(
                    value=original_value,
                    entity_type="organisation",
                    source_document=source_document,
                    source_position={
                        "start": start,
                        "end": end,
                        "national_id": national_id,
                        "relation": relation,
                    },
                )
            )

        filtered_results = []

    for item in results:
        value = normalize_text(item["value"]).strip()
        national_id = item["provenance"]["source_position"]["national_id"]

        is_nested = any(
            value != normalize_text(other["value"]).strip()
            and value in normalize_text(other["value"]).strip()
            and national_id is not None
            and national_id == other["provenance"]["source_position"]["national_id"]
            for other in results
        )

        if not is_nested:
            filtered_results.append(item)

    return filtered_results
                          
