# Persian Corporate Document Extraction Pipeline

A rule-based pipeline for extracting structured evidence from 20 Persian corporate documents in TXT, PDF, DOCX, and HTML-based XLS formats.

## Features

- Parses TXT, PDF, DOCX, and XLS documents.
- Uses Persian OCR for scanned PDFs.
- Extracts organisations, people, dates, amounts, and explicit relationships.
- Saves raw extractions separately for each source document.
- Preserves source document names and provenance.
- Applies human-reviewed corrections without modifying raw extraction files.
- Loads deduplicated organisations, people, and relationships into SQLite.
- Supports repeated execution.

## Requirements

- Python 3.10 or newer
- Poppler utilities
- Tesseract OCR with Persian language data

### Install system dependencies on Ubuntu

```bash
sudo apt update
sudo apt install poppler-utils tesseract-ocr tesseract-ocr-fas


##Set up Python environment

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt


##Run the pipeline

python run.py corpus


##Run tests

python -m unittest discover -v



##Database
#Example query to find people associated with more than one organisation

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

# Project Demonstration Video – Viewing Instructions

Due to the large file size, GitHub does not support direct video preview for this file.

To watch the demonstration video, please follow these steps:

1. Open the **video** folder in the repository.
2. Click on **Assessment_Demo.mp4**.
3. On the video page, click the **Raw** option located in the upper-right corner.

The video will then be downloaded to your computer. Once the download is complete, open the MP4 file using a video player.







