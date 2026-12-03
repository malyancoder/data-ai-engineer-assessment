# Persian Corporate Document Extraction Pipeline

A rule-based pipeline for extracting structured evidence from 20 Persian corporate documents in TXT, PDF, DOCX, and HTML-based XLS formats.

## Features

- Parses four document formats.
- Uses Persian OCR for scanned PDFs.
- Extracts organisations, people, dates, amounts, and explicit relationships.
- Saves raw evidence separately for each source document.
- Preserves original extracted values and source positions.
- Loads deduplicated entities and relationships into SQLite.
- Supports repeated execution without duplicating database records.

## Requirements

- Python 3.10 or newer
- `pdftotext` and `pdftoppm` (Poppler)
- Tesseract OCR with Persian language data

On Ubuntu, install system dependencies:

```bash
sudo apt update
sudo apt install poppler-utils tesseract-ocr tesseract-ocr-fas0

