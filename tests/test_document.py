import unittest
from io import BytesIO
from unittest.mock import Mock, patch

from pypdf import PdfWriter

from backend.document import extract_text


class DocumentTests(unittest.TestCase):
    def test_incomplete_pdf_reports_unreadable_file(self):
        with self.assertRaisesRegex(ValueError, "Please upload a valid PDF file"):
            extract_text(b"%PDF-1.7\n")

    def test_password_protected_pdf_asks_for_unlocked_copy(self):
        writer = PdfWriter()
        writer.add_blank_page(width=100, height=100)
        writer.encrypt("course-password")
        pdf = BytesIO()
        writer.write(pdf)

        with self.assertRaisesRegex(ValueError, "Please upload an unlocked copy"):
            extract_text(pdf.getvalue())

    @patch("backend.document.PdfReader")
    def test_text_limit_accepts_boundary_and_rejects_larger_documents(self, reader):
        page = Mock()
        reader.return_value.pages = [page]

        at_limit = "a" * 60_000
        page.extract_text.return_value = at_limit
        self.assertEqual(extract_text(b"sample"), at_limit)

        page.extract_text.return_value = at_limit + "a"
        with self.assertRaisesRegex(ValueError, "maximum 60,000 extracted characters"):
            extract_text(b"sample")
