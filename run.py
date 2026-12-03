from pathlib import Path
import argparse

from app.pipeline.runner import run_pipeline
from app.database.schema import create_database
from app.database.loader import load_raw_data
from app.corrections import process_all_documents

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
    corrections_dir = Path("corrections")
    corrected_dir = Path("output/corrected")
    database_path = Path("output/database/assessment.db")
    new_database_path = Path("output/database/assessment_new.db")

    reports = run_pipeline(corpus_dir, raw_dir)
    process_all_documents(
        raw_dir=raw_dir,
        corrections_dir=corrections_dir,
        corrected_dir=corrected_dir,

    )

    new_database_path.unlink(missing_ok=True)
    create_database(new_database_path)
    load_raw_data(corrected_dir, new_database_path)
    

    new_database_path.replace(database_path)



    print("\nDatabase created and loaded successfully.")
    print(f"Documents processed: {len(reports)}")
    print(f"Database: {database_path}")


if __name__ == "__main__":
    main()
