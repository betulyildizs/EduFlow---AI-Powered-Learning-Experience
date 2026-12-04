"""Owner 2: PDF extraction and future retrieval."""
import io
from pypdf import PdfReader

def extract_text(pdf_bytes):
    if not pdf_bytes: raise ValueError('Empty file')
    reader = PdfReader(io.BytesIO(pdf_bytes))
    text = '\n'.join(page.extract_text() or '' for page in reader.pages).strip()
    if not text: raise ValueError('No readable text. Scanned PDFs require OCR.')
    if len(text) > 60000: raise ValueError('Please use a shorter PDF (maximum 60,000 extracted characters).')
    return text
