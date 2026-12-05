import unittest

from app.extractors.person_extractor import extract_people


class TestExtractPeople(unittest.TestCase):

    def test_extract_simple_person_name(self):
        text = "علی رضایی با کد ملی 1234567890"

        result = extract_people(text, "test.pdf")

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["value"], "علی رضایی")

    def test_remove_person_titles(self):
        text = "آقای علی رضایی با کد ملی 1234567890"

        result = extract_people(text, "test.pdf")

        self.assertEqual(result[0]["value"], "علی رضایی")

    def test_remove_job_title_and_company_name(self):
        text = "مدیرعامل شرکت، علی رضایی با کد ملی 1234567890"

        result = extract_people(text, "test.pdf")

        self.assertEqual(result[0]["value"], "علی رضایی")

    def test_remove_bidi_control_characters(self):
        text = (
            "\u202bآقای محمد اسفندیار با شماره ملی "
            "\u202a6599641504\u202c\u202c"
        )

        result = extract_people(text, "test.pdf")

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["value"], "محمد اسفندیار")
        self.assertEqual(
            result[0]["provenance"]["source_position"]["national_code"],
            "6599641504"
        )

    def test_extract_multiple_people(self):
        text = (
            "آقای محمد اسفندیار با شماره ملی 6599641504\n"
            "آقایان سلمان منظری توکلی با شماره ملی 3131533102\n"
            "مهرداد رضایی زاده با شماره ملی 3051148075\n"
            "عبداله شیرمحمدپور گرجانی با شماره ملی 1461343135"
        )

        result = extract_people(text, "doc_15.pdf")

        expected = [
            "محمد اسفندیار",
            "سلمان منظری توکلی",
            "مهرداد رضایی زاده",
            "عبداله شیرمحمدپور گرجانی",
        ]

        self.assertEqual(
            [person["value"] for person in result],
            expected
        )


if __name__ == "__main__":
    unittest.main()
