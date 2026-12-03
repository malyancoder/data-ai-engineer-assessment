import unittest

from app.corrections import apply_corrections


class TestApplyCorrections(unittest.TestCase):

    def setUp(self):
        self.raw_data = {
            "document": "doc_08.pdf",
            "extractions": [
                {
                    "value": "شرکت توسعه اقتصادی آرین",
                    "type": "organisation",
                    "provenance": {
                        "source_position": {
                            "national_id": "wrong-id"
                        }
                    }
                }
            ]
        }

        self.corrections_data = {
            "document": "doc_08.pdf",
            "corrections": [
                {
                    "operation": "replace",
                    "type": "organisation",
                    "field": "national_id",
                    "old_value": "wrong-id",
                    "new_value": "10320504669",
                    "reason": "Human verification"
                }
            ]
        }

    def test_replace_national_id(self):
        result = apply_corrections(
            self.raw_data,
            self.corrections_data
        )

        item = result["extractions"][0]

        self.assertEqual(
            item["provenance"]["source_position"]["national_id"],
            "10320504669"
        )

    def test_raw_data_remains_unchanged(self):
        original_id = self.raw_data["extractions"][0][
            "provenance"
        ]["source_position"]["national_id"]

        apply_corrections(
            self.raw_data,
            self.corrections_data
        )

        self.assertEqual(original_id, "wrong-id")

    def test_wrong_document_raises_error(self):
        corrections = {
            **self.corrections_data,
            "document": "doc_09.pdf"
        }

        with self.assertRaises(ValueError):
            apply_corrections(self.raw_data, corrections)


if __name__ == "__main__":
    unittest.main()
