# Persian Corporate Document Extraction Pipeline

A rule-based data extraction pipeline for 20 Persian corporate documents in TXT, PDF, DOCX, and XLS formats.

## Features

- Parses TXT, PDF, DOCX, and XLS documents.
- Uses Persian OCR for scanned PDF documents.
- Extracts organisations, people, dates, amounts, and explicit relationships.
- Preserves source document names and evidence positions.
- Stores raw extraction results separately for each document.
- Applies human-reviewed corrections without modifying raw data.
- Loads structured data into an SQLite database.
- Supports repeated pipeline execution.

## Requirements

- Python 3.10 or newer
- Poppler utilities
- Tesseract OCR with Persian language data

## Installation

Install system dependencies on Ubuntu:

`sudo apt update`

`sudo apt install poppler-utils tesseract-ocr tesseract-ocr-fas`

Create and activate a virtual environment:

`python3 -m venv .venv`

`source .venv/bin/activate`

Install Python dependencies:

`pip install -r requirements.txt`

## Run the Pipeline

`python run.py corpus`

## Run Tests

`python -m unittest discover -s tests -v`

## Output Structure

- `corpus/`: Original source documents.
- `output/raw/`: Original extraction results.
- `output/corrected/`: Results after applying human-reviewed corrections.
- `output/database/assessment.db`: SQLite database.
- `corrections/`: Human-reviewed correction instructions.
- `tests/`: Automated tests.

## Database

The SQLite database contains these tables:

- `documents`
- `organisations`
- `organisation_names`
- `people`
- `person_names`
- `relations`

Example query: find people associated with more than one organisation.

    SELECT
        p.canonical_name,
        p.national_code,
        COUNT(DISTINCT r.organisation_id) AS organisation_count,
        GROUP_CONCAT(DISTINCT o.canonical_name) AS organisations
    FROM people p
    JOIN relations r ON r.person_id = p.id
    JOIN organisations o ON o.id = r.organisation_id
    GROUP BY p.id
    HAVING COUNT(DISTINCT r.organisation_id) > 1;

## Notes

- Extraction is rule-based and designed for the provided Persian document corpus.
- Raw extraction results are preserved separately from corrected results.
- OCR-based extraction results may require manual review.

## Project Demonstration Video – Viewing Instructions

Due to the large file size, GitHub does not support direct video preview for this file.

To watch the demonstration video:

1. Open the `video` folder in the repository.
2. Click on `Assessment_Demo.mp4`.
3. On the video page, click the **Raw** option in the upper-right corner.
4. The video will download to your computer. Open the MP4 file using a video player.
