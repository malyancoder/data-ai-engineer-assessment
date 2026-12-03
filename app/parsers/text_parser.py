from pathlib import Path


def parse_text_file(file_path: Path) -> str:
    """
    Read a UTF-8 text file, with or without BOM.
    """
    return file_path.read_text(encoding="utf-8-sig")
