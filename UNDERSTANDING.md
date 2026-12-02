# Understanding the Assessment

## Goal
Build a reproducible document-processing pipeline for the 20 provided Persian documents.

## Extraction
Read each document using an appropriate parser, preserving its original values, spelling, and structure. Generate a separate raw JSON file for each source document, including provenance such as filename and source position.

## Data Model
Store normalized entities and relations in SQLite:
- Organisations
- People
- Relations between people and organisations

Keep raw extraction separate from the normalized database. Preserve alternative spellings and avoid merging entities without reliable identifiers or evidence.

## Reliability
Support repeatable execution without duplicate database records. Record extraction limitations and manually verified errors in CHECK.md.

## Validation
Review extracted data against the original documents, document technical decisions, and test the required cross-organisation query.
