from pathlib import Path
from docx import Document


def parse_docx_file(file_path: Path) -> str:
    """
    Extract paragraphs and tables from a DOCX document.
    """
    document = Document(file_path)
    content = []

    for paragraph in document.paragraphs:
        text = paragraph.text.strip()
        if text:
            content.append(text)

    for table in document.tables:
        for row in table.rows:
            cells = [cell.text.strip() for cell in row.cells]
            content.append(" | ".join(cells))

    return "\n".join(content)
