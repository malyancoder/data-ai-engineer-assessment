from copy import deepcopy
import json
from pathlib import Path

def apply_corrections(
    raw_data: dict,
    corrections_data: dict,
) -> dict:
    """
    Apply human-reviewed corrections to a copy of raw extractions.
    The original raw data remains unchanged.
    """

    corrected_data = deepcopy(raw_data)

    if corrected_data["document"] != corrections_data["document"]:
        raise ValueError("Document names do not match.")

    for correction in corrections_data["corrections"]:
        operation = correction["operation"]
        entity_type = correction["type"]
        field = correction["field"]

        if operation == "replace":
            matched = False

            for item in corrected_data["extractions"]:
                if item["type"] != entity_type:
                    continue

                if field == "value":
                    current_value = item["value"]
                    target = item
                else:
                    source_position = item["provenance"]["source_position"]
                    current_value = source_position.get(field)
                    target = source_position

                if current_value != correction["old_value"]:
                    continue

                target[field] = correction["new_value"]

                if correction.get("source_field"):
                    source_position = item["provenance"]["source_position"]
                    source_position["source_field"] = correction["source_field"]

                item["correction"] = {
                    "reason": correction["reason"],
                    "method": "human_review",
                }

                matched = True
                break

            if not matched:
                raise ValueError(
                    f"Could not find matching extraction: {correction}"
                )

        elif operation == "add":
            if field != "value":
                raise ValueError("Add operation currently supports only value.")

            corrected_data["extractions"].append({
                "value": correction["new_value"],
                "type": entity_type,
                "provenance": {
                    "source_document": corrected_data["document"],
                    "source_position": {
                        "source_field": correction["source_field"],
                    },
                },
                "correction": {
                    "reason": correction["reason"],
                    "method": "human_review",
                },
            })

        else:
            raise ValueError(f"Unknown correction operation: {operation}")

    return corrected_data
def process_all_documents(
    raw_dir: Path,
    corrections_dir: Path,
    corrected_dir: Path,
) -> None:
    """
    Create corrected JSON files for all source documents.
    Apply human corrections only when a correction file exists.
    """

    corrected_dir.mkdir(parents=True, exist_ok=True)

    for raw_path in sorted(raw_dir.glob("*.json")):
        raw_data = json.loads(
            raw_path.read_text(encoding="utf-8")
        )

        correction_path = corrections_dir / raw_path.name

        if correction_path.exists():
            corrections_data = json.loads(
                correction_path.read_text(encoding="utf-8")
            )

            corrected_data = apply_corrections(
                raw_data,
                corrections_data,
            )
        else:
            corrected_data = raw_data

        output_path = corrected_dir / raw_path.name

        output_path.write_text(
            json.dumps(
                corrected_data,
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )

        print(f"Processed: {raw_path.name}")
