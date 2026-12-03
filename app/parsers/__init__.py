from pathlib import Path

from app.parsers.text_parser import parse_text_file
from app.parsers.docx_parser import parse_docx_file
from app.parsers.pdf_parser import parse_pdf_file
from app.parsers.html_parser import parse_html_tables


def parse_document(file_path: Path) -> dict:
    """
    Detect document format and route it to the appropriate parser.
    """
    suffix = file_path.suffix.lower()

    if suffix == ".txt":
        return {
            "format": "txt",
            "content": parse_text_file(file_path),
        }

    if suffix == ".docx":
        return {
            "format": "docx",
            "content": parse_docx_file(file_path),
        }

    if suffix == ".pdf":
        return {
            "format": "pdf",
            "content": parse_pdf_file(file_path),
        }

    if suffix == ".xls":
        with file_path.open("rb") as file:
            signature = file.read(512).lstrip().lower()

        if b"<html" in signature or b"<!doctype html" in signature:
            return {
                "format": "html",
                "content": parse_html_tables(file_path),
            }

        raise ValueError(f"Unsupported XLS format: {file_path}")

    raise ValueError(f"Unsupported document format: {file_path}")
