import unittest
from unittest.mock import Mock, patch

from backend.document import extract_pdf_chunks


class DocumentChunkTests(unittest.TestCase):
    @patch("backend.document.PdfReader")
    def test_chunks_overlap_without_crossing_pages(self, reader):
        words = [f"word{number}" for number in range(61)]
        reader.return_value.pages = [
            Mock(**{"extract_text.return_value": " ".join(words)}),
            Mock(**{"extract_text.return_value": ""}),
            Mock(**{"extract_text.return_value": "Text on page three."}),
        ]

        chunks = extract_pdf_chunks(b"sample")

        self.assertEqual([chunk["page"] for chunk in chunks], [1, 1, 3])
        self.assertEqual([chunk["chunk_index"] for chunk in chunks], [0, 1, 2])
        self.assertEqual(chunks[0]["text"].split(), words[:60])
        self.assertEqual(chunks[1]["text"].split(), words[50:])
        self.assertEqual(chunks[2]["text"], "Text on page three.")
