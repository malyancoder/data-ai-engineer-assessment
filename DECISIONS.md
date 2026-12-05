# Engineering Decisions Log

## 2026-12-02 — Initial repository and document review

- Initialized a Git repository and created a dedicated `main` branch.
- Reviewed the assessment brief before implementation.
- Inspected all 20 source documents and identified four input formats: TXT, PDF, DOCX, and HTML content stored with an XLS extension.
- Kept the original corpus unchanged.

## 2026-12-02 — Document parsing strategy

- Used Python standard-library tools for TXT and HTML parsing.
- Used `python-docx` for DOCX files.
- Used `pdftotext` for text-based PDFs.
- Used `pdftoppm` and Persian Tesseract OCR for scanned PDFs.
- Preserved HTML table, row, cell, colspan, and rowspan information.
- Avoided treating the HTML-based XLS file as a native Excel workbook.

## 2026-12-02 — Extraction strategy

- Implemented separate extractors for organisations, people, dates, amounts, and relationships.
- Used explicit identifiers when available.
- Preserved original values and source character positions in raw evidence.
- Avoided merging entities based only on similar names.
- Used regular expressions for explicit text patterns rather than claiming semantic understanding.
- Documented extraction gaps instead of inventing missing values.

## 2026-12-02 — Organisation extraction correction

- Tested organisation extraction against multiple corporate notices.
- Found a false positive where a company name nested inside a larger institution name was extracted independently.
- Adjusted the extractor to remove nested matches sharing the same national ID.
- Re-tested the affected documents.

## 2026-12-02 — Person and date extraction

- Implemented person extraction using explicit 10-digit national codes.
- Implemented date extraction for year-first and day-first numeric formats.
- Preserved original date strings rather than converting calendar systems or changing source values.
- Tested the extractors on representative TXT documents.

## 2026-12-02 — Amount extraction limitations

- Implemented an initial rule-based amount extractor.
- Tested it against DOCX, TXT, and PDF examples.
- Found that OCR spacing and Persian/Arabic number formatting reduce extraction coverage.
- Kept the known limitations documented rather than treating missing values as zero.

## 2026-12-03 — Relationship extraction

- Implemented explicit person-to-represented-organisation relationship extraction.
- Tested the first text layout in doc_19.txt.
- Found a second layout in doc_20.txt where the role appears before the represented organisation.
- Added a second pattern and tested both documents again.
- Result: 5 relationships extracted from doc_19 and 5 from doc_20.

## 2026-12-03 — Raw output and pipeline

- Implemented one JSON output file per source document.
- Added a central document parser and a one-command pipeline.
- Executed `python run.py corpus/`.
- Result: all 20 documents processed.

## 2026-12-03 — SQLite database

- Created SQLite tables for documents, organisations, organisation names, people, person names, and relations.
- Used explicit national identifiers for entity deduplication.
- Initially found that the relation loader discarded all relationships because organisation-name matching was too strict.
- Changed the loader to preserve organisations without known national IDs using NULL identifiers.
- Re-ran the loader and confirmed 10 relationships were stored.

## 2026-12-03 — Cross-organisation query

- Tested the required multi-organisation query using one SQL SELECT.
- Successfully identified Mansour Soltani in two organisations.
- Used COUNT(DISTINCT organisation_id) to avoid counting multiple roles in the same organisation as separate organisations.

## 2026-12-03 — Idempotency test

- Executed the complete pipeline more than once.
- Compared database row counts before and after the repeated execution.
- Counts remained unchanged:
  - documents: 20
  - organisations: 22
  - organisation_names: 29
  - people: 15
  - person_names: 16
  - relations: 10

## Remaining limitations

- Amount extraction is incomplete for OCR-heavy and irregularly formatted documents.
- Financial table interpretation is not complete.
- Relationship extraction currently supports explicit representation patterns only.
- Some PDF tables require human verification.
- CHECK.md records the known coverage gaps and manual review observations.

## 2026-12-03 — Human-reviewed correction workflow

- Added a separate correction workflow for reviewed extraction errors.
- Kept original raw JSON files unchanged.
- Stored correction instructions separately in the corrections directory.
- Generated corrected JSON files in output/corrected/.
- Rebuilt the SQLite database using corrected extraction results.
- Added automated tests for correction application and raw-data preservation.
- All 3 correction tests passed.
- Verified the corrected organisation national ID for Tose'e Eghtesadi Aryan.

## 2026-12-05 — Extraction improvements and final validation

- Improved Persian text normalization, including Arabic/Persian character variants, zero-width non-joiners, and bidirectional control characters.
- Improved organisation extraction and explicit relationship-role detection.
- Improved person extraction using explicit national codes and filtering of titles and organisation names.
- Added automated organisation and person extractor tests.
- Re-ran the complete pipeline on all 20 source documents.
- Verified that raw extraction files remain separate from corrected output.
- Final raw extraction totals:
  - organisations: 44
  - people: 20
  - dates: 79
  - amounts: 6
  - relations: 10
  - total extraction records: 159
- Final SQLite row counts:
  - documents: 20
  - organisations: 22
  - organisation_names: 30
  - people: 19
  - person_names: 20
  - relations: 10
- Ran the automated test suite: all 11 tests passed.
- Ran `git diff --check` before committing the final changes.
- Remaining limitations and document-level observations are recorded in CHECK.md.
