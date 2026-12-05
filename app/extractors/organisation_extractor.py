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

    bidi_controls = "\u202a\u202b\u202c\u202d\u202e"
    return text.translate({ord(char): " " for char in bidi_controls})


def extract_organisations(
    text: str,
    source_document: str,
) -> list[dict[str, Any]]:
    """Extract organisations and their explicit roles."""

    normalized = normalize_text(text)
    results = []
    seen = set()

    patterns = [
        (
            "main",
            r"(?m)^\s*(?:آگهی\s+تغییرات\s+)?"
            r"(?P<value>شرکت\s+.{2,100}?)"
            r"\s+(?:شرکت\s+سهامی|سهامی\s+خاص|سهامی\s+عام)"
            r".{0,100}?(?:شناسه\s*ملی)\s*[:：]?\s*"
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
            r"نماینده\s+(?P<value>.+?)\s+به\s+سمت",
        ),
        (
            "identified",
            r"(?P<value>(?:شرکت|مؤسسه|موسسه|بانک)\s+"
            r"(?:(?!(?:شرکت|مؤسسه|موسسه|بانک)\s).){2,100}?)"
            r"\s+(?:به\s+شناسه\s*ملی|شماره\s*ملی|ش\s*م)\s*"
            r"(?P<id>[0-9۰-۹]{11})",
        ),
        (
            "issuer",
            r"ناشر\s*[:：]\s*(?P<value>(?:شرکت|مؤسسه|موسسه|بانک)\s+.{2,100}?)"
            r"(?=\s*[,،؛;\n]|$)",
        ),
        (
            "guarantor",
            r"ضامن\s*[:：]\s*(?P<value>(?:شرکت|مؤسسه|موسسه|بانک)\s+.{2,100}?)"
            r"(?=\s*[,،؛;\n]|$)",
        ),
        (
            "auditor",
            r"حسابرس\s*[:：]\s*(?P<value>(?:شرکت|مؤسسه|موسسه|بانک)\s+.{2,100}?)"
            r"(?=\s*[,،؛;\n]|$)",
        ),
        (
            "sales_agent",
            r"عامل\s+فروش\s*[:：]\s*(?P<value>(?:شرکت|مؤسسه|موسسه|بانک)\s+.{2,100}?)"
            r"(?=\s*[,،؛;\n]|$)",
        ),
        (
            "payment_agent",
            r"عامل\s+پرداخت\s*[:：]\s*(?P<value>(?:شرکت|مؤسسه|موسسه|بانک)\s+.{2,100}?)"
            r"(?=\s*[,،؛;\n]|$)",
        ),
        (
            "underwriting_commitment",
            r"متعهدین\s+پذیره\s+نویسی\s*[:：]\s*"
            r"(?P<value>.+?)(?=؛|;|\n|$)",
        ),
        (
            "market_maker",
            r"بازارگردانان\s*[:：]\s*(?P<value>.+?)(?=؛|;|\n|$)",
        ),
    ]

    for relation, pattern in patterns:
        for match in re.finditer(pattern, normalized):
            start = match.start("value")
            end = match.end("value")
            captured = text[start:end].strip()

            # Extract individual organisations from role lists.
            if relation in {"underwriting_commitment", "market_maker"}:
                captured = re.sub(
                    r"^سندیکایی\s+متشکل\s+از\s+",
                    "",
                    captured,
                )

                parts = re.split(
                    r"\s+و\s+|[،,]\s*",
                    captured,
                )
            else:
                parts = [captured]

            cursor = start

            for part in parts:
                value = part.strip().rstrip("،,؛;")
                if not value:
                    continue

                # Locate each original value to preserve its evidence offsets.
                value_start = normalized.find(value, cursor, end)
                if value_start == -1:
                    value_start = normalized.find(
                        normalize_text(value), cursor, end
                    )
                if value_start == -1:
                    continue


                value_end = value_start + len(value)

                original_span = text[value_start:value_end]

                legal_suffix = re.search(
                    r"\s*\((?:با مسئولیت محدود|سهامی عام|سهامی خاص)\)\s*$",
                    original_span,
                )

                if legal_suffix:
                    value_end = value_start + legal_suffix.start()


                national_id = match.groupdict().get("id")

                value = re.sub(
                    r"\s*\((?:با مسئولیت محدود|سهامی عام|سهامی خاص)\)\s*$",
                    "",
                    value,
                ).strip()

                key = (value, national_id, relation)
                if key in seen:
                    cursor = value_end
                    continue

                seen.add(key)

                results.append(
                    create_evidence(
                        value=value,
                        entity_type="organisation",
                        source_document=source_document,
                        source_position={
                            "start": value_start,
                            "end": value_end,
                            "national_id": national_id,
                            "relation": relation,
                        },
                    )
                )

                cursor = value_end

    return results
