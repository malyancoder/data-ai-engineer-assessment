import json
import re
import sqlite3
from pathlib import Path


def ascii_digits(value):
    return str(value).translate(
        str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789")
    )


def valid_code(value, length):
    if not value:
        return None

    code = ascii_digits(value)
    return code if re.fullmatch(rf"\d{{{length}}}", code) else None


def normalize_name(value):
    return re.sub(
        r"\s+",
        " ",
        value.replace("ي", "ی").replace("ك", "ک").strip()
    )


def load_raw_data(raw_dir: Path, database_path: Path) -> None:
    with sqlite3.connect(database_path) as connection:
        connection.execute("PRAGMA foreign_keys = ON")

        for json_path in sorted(raw_dir.glob("*.json")):
            data = json.loads(
                json_path.read_text(encoding="utf-8")
            )
            filename = data["document"]

            connection.execute(
                "INSERT OR IGNORE INTO documents(filename) VALUES (?)",
                (filename,),
            )
            document_id = connection.execute(
                "SELECT id FROM documents WHERE filename = ?",
                (filename,),
            ).fetchone()[0]

            people_by_code = {}
            organisations_by_id = {}

            # Load people
            for item in data["extractions"]:
                if item["type"] != "person":
                    continue

                position = item["provenance"]["source_position"]
                code = valid_code(position.get("national_code"), 10)

                if not code:
                    continue

                name = item["value"].strip()

                connection.execute(
                    """
                    INSERT OR IGNORE INTO people
                    (national_code, canonical_name)
                    VALUES (?, ?)
                    """,
                    (code, name),
                )

                person_id = connection.execute(
                    "SELECT id FROM people WHERE national_code = ?",
                    (code,),
                ).fetchone()[0]

                connection.execute(
                    """
                    INSERT OR IGNORE INTO person_names
                    (person_id, name, source_document_id)
                    VALUES (?, ?, ?)
                    """,
                    (person_id, name, document_id),
                )

                people_by_code[code] = person_id

            # Load organisations with explicit national IDs
            for item in data["extractions"]:
                if item["type"] != "organisation":
                    continue

                position = item["provenance"]["source_position"]
                code = valid_code(position.get("national_id"), 11)

                if not code:
                    continue

                name = item["value"].strip()

                connection.execute(
                    """
                    INSERT OR IGNORE INTO organisations
                    (national_id, canonical_name)
                    VALUES (?, ?)
                    """,
                    (code, name),
                )

                organisation_id = connection.execute(
                    "SELECT id FROM organisations WHERE national_id = ?",
                    (code,),
                ).fetchone()[0]

                connection.execute(
                    """
                    INSERT OR IGNORE INTO organisation_names
                    (organisation_id, name, source_document_id)
                    VALUES (?, ?, ?)
                    """,
                    (organisation_id, name, document_id),
                )

                organisations_by_id[code] = organisation_id

            # Load explicit relations
            for item in data["extractions"]:
                if item["type"] != "relation":
                    continue

                position = item["provenance"]["source_position"]
                person_code = valid_code(
                    position.get("person_code"), 10
                )
                organisation_name = position.get(
                    "organisation", ""
                ).strip()

                if not person_code or person_code not in people_by_code:
                    continue

                if not organisation_name:
                    continue

                person_id = people_by_code[person_code]
                normalized_org = normalize_name(organisation_name)

                # Try to find the organisation by its known names
                organisation_id = None

                for org_item in data["extractions"]:
                    if org_item["type"] != "organisation":
                        continue

                    org_name = org_item["value"].strip()

                    if normalize_name(org_name) == normalized_org:
                        org_position = org_item["provenance"][
                            "source_position"
                        ]
                        org_code = valid_code(
                            org_position.get("national_id"), 11
                        )

                        if org_code:
                            organisation_id = organisations_by_id.get(
                                org_code
                            )
                            break

                # If no identified organisation exists, keep its name
                if organisation_id is None:
                    existing = connection.execute(
                        """
                        SELECT id FROM organisations
                        WHERE national_id IS NULL
                          AND canonical_name = ?
                        """,
                        (organisation_name,),
                    ).fetchone()

                    if existing:
                        organisation_id = existing[0]
                    else:
                        cursor = connection.execute(
                            """
                            INSERT INTO organisations
                            (national_id, canonical_name)
                            VALUES (NULL, ?)
                            """,
                            (organisation_name,),
                        )
                        organisation_id = cursor.lastrowid

                    connection.execute(
                        """
                        INSERT OR IGNORE INTO organisation_names
                        (organisation_id, name, source_document_id)
                        VALUES (?, ?, ?)
                        """,
                        (
                            organisation_id,
                            organisation_name,
                            document_id,
                        ),
                    )

                relation_type = position.get(
                    "relation_type", "unknown"
                )
                role = position.get("role")
                evidence = item["value"]

                # Explicit duplicate check, including nullable fields
                exists = connection.execute(
                    """
                    SELECT 1 FROM relations
                    WHERE person_id = ?
                      AND organisation_id = ?
                      AND relation_type = ?
                      AND role IS ?
                      AND source_document_id = ?
                      AND evidence = ?
                    """,
                    (
                        person_id,
                        organisation_id,
                        relation_type,
                        role,
                        document_id,
                        evidence,
                    ),
                ).fetchone()

                if not exists:
                    connection.execute(
                        """
                        INSERT INTO relations (
                            person_id, organisation_id, relation_type,
                            role, event_date, source_document_id,
                            source_start, source_end, evidence
                        )
                        VALUES (?, ?, ?, ?, NULL, ?, ?, ?, ?)
                        """,
                        (
                            person_id,
                            organisation_id,
                            relation_type,
                            role,
                            document_id,
                            position.get("start"),
                            position.get("end"),
                            evidence,
                        ),
                    )

        connection.commit()
