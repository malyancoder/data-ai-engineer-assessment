import unittest

from app.extractors.organisation_extractor import extract_organisations


class TestExtractOrganisations(unittest.TestCase):

    def test_extract_organisation_with_national_id(self):
        text = (
            "شرکت توسعه اقتصادی آرین سهامی خاص "
            "با شناسه ملی 10320504669"
        )

        result = extract_organisations(text, "test.pdf")

        self.assertEqual(len(result), 1)
        self.assertIn("شرکت توسعه اقتصادی آرین", result[0]["value"])
        self.assertEqual(
            result[0]["provenance"]["source_position"]["national_id"],
            "10320504669",
        )

    def test_extract_issuer_without_national_id(self):
        text = "ناشر: شرکت واسط مالی شهریور پنجم (با مسئولیت محدود)"

        result = extract_organisations(text, "doc_01.docx")

        self.assertEqual(len(result), 1)
        self.assertEqual(
            result[0]["value"],
            "شرکت واسط مالی شهریور پنجم",
        )

    def test_extract_multiple_organisations_from_one_role(self):
        text = (
            "متعهدین پذیره‌نویسی: "
            "شرکت تأمین سرمایه کاردان و "
            "شرکت تأمین سرمایه سپهر"
        )

        result = extract_organisations(text, "test.pdf")

        values = [item["value"] for item in result]

        self.assertIn("شرکت تأمین سرمایه کاردان", values)
        self.assertIn("شرکت تأمین سرمایه سپهر", values)


if __name__ == "__main__":
    unittest.main()
