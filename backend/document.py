"""Owner 2: PDF extraction and future retrieval."""

from io import BytesIO

from pypdf import PdfReader
from pypdf.errors import DependencyError, FileNotDecryptedError, PyPdfError


def extract_text(pdf_bytes: bytes) -> str:
    """Return readable course text from an uploaded PDF."""
    if not pdf_bytes:
        raise ValueError("Empty file")

    try:
        reader = PdfReader(BytesIO(pdf_bytes))
        text = "\n".join(page.extract_text() or "" for page in reader.pages).strip()
    except (FileNotDecryptedError, DependencyError) as error:
        raise ValueError("Please upload an unlocked copy of this encrypted PDF.") from error
    except PyPdfError as error:
        raise ValueError("Could not read this PDF. Please upload a valid PDF file.") from error

    if not text:
        raise ValueError("No readable text. Scanned PDFs require OCR.")
    if len(text) > 60_000:
        raise ValueError("Please use a shorter PDF (maximum 60,000 extracted characters).")
    return text
