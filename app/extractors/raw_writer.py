import json
from pathlib import Path


def save_raw_extractions(
    document_name: str,
    extractions: list[dict],
    output_dir: Path,
) -> Path:
    """
    Save raw extractions for one document as a separate JSON file.
    """
    output_dir.mkdir(parents=True, exist_ok=True)

    output_path = output_dir / f"{Path(document_name).stem}.json"

    data = {
        "document": document_name,
        "extractions": extractions,
    }

    output_path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    return output_path
