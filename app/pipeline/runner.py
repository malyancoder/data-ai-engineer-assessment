from pathlib import Path

from app.parsers import parse_document
from app.extractors.organisation_extractor import extract_organisations
from app.extractors.person_extractor import extract_people
from app.extractors.date_extractor import extract_dates
from app.extractors.amount_extractor import extract_amounts
from app.extractors.relation_extractor import extract_relations
from app.extractors.raw_writer import save_raw_extractions


def flatten_html_tables(tables: list) -> str:
    """Convert HTML table cells to text for extraction."""
    rows = []

    for table in tables:
        for row in table:
            cells = [cell["text"] for cell in row]
            rows.append(" | ".join(cells))

    return "\n".join(rows)


def process_document(file_path: Path, output_dir: Path) -> dict:
    """Parse one document and run all extraction modules."""

    parsed = parse_document(file_path)
    content = parsed["content"]

    if parsed["format"] == "html":
        text = flatten_html_tables(content)
    else:
        text = content

    extractions = []

    extractors = [
        extract_organisations,
        extract_people,
        extract_dates,
        extract_amounts,
        extract_relations,
    ]

    for extractor in extractors:
        extractions.extend(
            extractor(text, file_path.name)
        )

    output_path = save_raw_extractions(
        document_name=file_path.name,
        extractions=extractions,
        output_dir=output_dir,
    )

    return {
        "document": file_path.name,
        "format": parsed["format"],
        "extractions": len(extractions),
        "output": str(output_path),
    }


def run_pipeline(corpus_dir: Path, output_dir: Path) -> list[dict]:
    """Process all supported documents in a corpus directory."""

    output_dir.mkdir(parents=True, exist_ok=True)
    reports = []

    files = sorted(
        path for path in corpus_dir.iterdir()
        if path.is_file()
    )

    for file_path in files:
        try:
            report = process_document(file_path, output_dir)
            reports.append(report)
            print(
                f"{report['document']}: "
                f"{report['extractions']} extractions"
            )
        except Exception as error:
            print(f"ERROR - {file_path.name}: {error}")

    print(f"\nProcessed: {len(reports)} / {len(files)} documents")
    return reports
