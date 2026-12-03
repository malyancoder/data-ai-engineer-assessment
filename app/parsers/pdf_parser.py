import subprocess
from pathlib import Path
import tempfile


def parse_pdf_file(file_path: Path) -> str:
    """
    Extract PDF text directly, or use Persian OCR if the PDF is scanned.
    """

    result = subprocess.run(
        ["pdftotext", "-layout", str(file_path), "-"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=True,
    )

    if result.stdout.strip():
        return result.stdout.strip()

    with tempfile.TemporaryDirectory() as temp_dir:
        output_prefix = Path(temp_dir) / "page"

        subprocess.run(
            [
                "pdftoppm",
                "-r", "300",
                "-png",
                str(file_path),
                str(output_prefix),
            ],
            capture_output=True,
            check=True,
        )

        images = sorted(Path(temp_dir).glob("page-*.png"))
        pages_text = []

        for image_path in images:
            ocr_result = subprocess.run(
                [
                    "tesseract",
                    str(image_path),
                    "stdout",
                    "-l", "fas",
                ],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=True,
            )

            pages_text.append(ocr_result.stdout.strip())

        return "\n\n".join(pages_text)
