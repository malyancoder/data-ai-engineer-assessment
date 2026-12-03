from pathlib import Path
import argparse

from app.pipeline.runner import run_pipeline
from app.database.schema import create_database
from app.database.loader import load_raw_data


def main():
    parser = argparse.ArgumentParser(
        description="Persian corporate document extraction pipeline"
    )
    parser.add_argument(
        "corpus_dir",
        help="Path to the corpus directory",
    )
    args = parser.parse_args()

    corpus_dir = Path(args.corpus_dir)

    if not corpus_dir.is_dir():
        parser.error(f"Corpus directory does not exist: {corpus_dir}")

    raw_dir = Path("output/raw")
    database_path = Path("output/database/assessment.db")

    reports = run_pipeline(corpus_dir, raw_dir)

    create_database(database_path)
    load_raw_data(raw_dir, database_path)

    print("\nDatabase created and loaded successfully.")
    print(f"Documents processed: {len(reports)}")
    print(f"Database: {database_path}")


if __name__ == "__main__":
    main()
