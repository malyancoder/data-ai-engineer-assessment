import sqlite3
from pathlib import Path


def create_database(database_path: Path) -> None:
    database_path.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(database_path) as connection:
        connection.execute("PRAGMA foreign_keys = ON")

        connection.executescript("""
        CREATE TABLE IF NOT EXISTS documents (
            id INTEGER PRIMARY KEY,
            filename TEXT NOT NULL UNIQUE
        );

        CREATE TABLE IF NOT EXISTS organisations (
            id INTEGER PRIMARY KEY,
            national_id TEXT UNIQUE,
            canonical_name TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS organisation_names (
            id INTEGER PRIMARY KEY,
            organisation_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            source_document_id INTEGER NOT NULL,
            UNIQUE (organisation_id, name, source_document_id),
            FOREIGN KEY (organisation_id) REFERENCES organisations(id),
            FOREIGN KEY (source_document_id) REFERENCES documents(id)
        );

        CREATE TABLE IF NOT EXISTS people (
            id INTEGER PRIMARY KEY,
            national_code TEXT UNIQUE,
            canonical_name TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS person_names (
            id INTEGER PRIMARY KEY,
            person_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            source_document_id INTEGER NOT NULL,
            UNIQUE (person_id, name, source_document_id),
            FOREIGN KEY (person_id) REFERENCES people(id),
            FOREIGN KEY (source_document_id) REFERENCES documents(id)
        );

        CREATE TABLE IF NOT EXISTS relations (
            id INTEGER PRIMARY KEY,
            person_id INTEGER NOT NULL,
            organisation_id INTEGER,
            relation_type TEXT NOT NULL,
            role TEXT,
            event_date TEXT,
            source_document_id INTEGER NOT NULL,
            source_start INTEGER,
            source_end INTEGER,
            evidence TEXT NOT NULL,
            UNIQUE (
                person_id, organisation_id, relation_type,
                role, event_date, source_document_id, evidence
            ),
            FOREIGN KEY (person_id) REFERENCES people(id),
            FOREIGN KEY (organisation_id) REFERENCES organisations(id),
            FOREIGN KEY (source_document_id) REFERENCES documents(id)
        );
        """)

        connection.commit()
