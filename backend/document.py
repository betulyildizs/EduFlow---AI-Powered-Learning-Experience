"""PDF text extraction and semantic retrieval for course materials."""

from hashlib import sha256
from io import BytesIO
from threading import Lock
from typing import TypedDict
from uuid import NAMESPACE_URL, uuid5

from pypdf import PdfReader
from pypdf.errors import DependencyError, FileNotDecryptedError, PyPdfError


EMBEDDING_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
COLLECTION = "course_passages"
CHUNK_WORDS = 60
CHUNK_OVERLAP = 10


class TextChunk(TypedDict):
    text: str
    page: int
    chunk_index: int


class SearchHit(TextChunk):
    score: float


def _read_pdf(pdf_bytes: bytes) -> tuple[str, list[str]]:
    if not pdf_bytes:
        raise ValueError("Empty file")

    try:
        reader = PdfReader(BytesIO(pdf_bytes))
        pages = [page.extract_text() or "" for page in reader.pages]
    except (FileNotDecryptedError, DependencyError) as error:
        raise ValueError("Please upload an unlocked copy of this encrypted PDF.") from error
    except PyPdfError as error:
        raise ValueError("Could not read this PDF. Please upload a valid PDF file.") from error

    text = "\n".join(pages).strip()
    if not text:
        raise ValueError("No readable text. Scanned PDFs require OCR.")
    if len(text) > 60_000:
        raise ValueError("Please use a shorter PDF (maximum 60,000 extracted characters).")
    return text, pages


def extract_text(pdf_bytes: bytes) -> str:
    """Return readable course text from an uploaded PDF."""
    text, _ = _read_pdf(pdf_bytes)
    return text


def extract_pdf_chunks(pdf_bytes: bytes) -> list[TextChunk]:
    """Return overlapping text chunks with one-based PDF page numbers."""
    _, pages = _read_pdf(pdf_bytes)
    chunks: list[TextChunk] = []
    step = CHUNK_WORDS - CHUNK_OVERLAP
    for page_number, page in enumerate(pages, start=1):
        words = page.split()
        for start in range(0, len(words), step):
            end = start + CHUNK_WORDS
            chunks.append({
                "text": " ".join(words[start:end]),
                "page": page_number,
                "chunk_index": len(chunks),
            })
            if end >= len(words):
                break
    return chunks


class DocumentIndex:
    """Index and search course material in an in-memory Qdrant collection."""

    def __init__(self) -> None:
        try:
            from fastembed import TextEmbedding
            from qdrant_client import QdrantClient, models
        except ImportError as error:
            raise RuntimeError("PDF search requires fastembed and qdrant-client.") from error

        self._embedding = TextEmbedding(model_name=EMBEDDING_MODEL)
        self._client = QdrantClient(":memory:")
        self._lock = Lock()
        self._client.create_collection(
            collection_name=COLLECTION,
            vectors_config=models.VectorParams(size=384, distance=models.Distance.COSINE),
        )

    def index_pdf(self, pdf_bytes: bytes) -> str:
        """Index PDF passages and return a document ID scoped to this index."""
        from qdrant_client import models

        chunks = extract_pdf_chunks(pdf_bytes)
        document_id = sha256(pdf_bytes).hexdigest()
        vectors = self._embedding.embed([chunk["text"] for chunk in chunks])
        points = [
            models.PointStruct(
                id=str(uuid5(NAMESPACE_URL, f"{document_id}:{chunk['chunk_index']}")),
                vector=vector.tolist(),
                payload={**chunk, "document_id": document_id},
            )
            for chunk, vector in zip(chunks, vectors, strict=True)
        ]
        with self._lock:
            self._client.upsert(collection_name=COLLECTION, points=points)
        return document_id

    def search(self, document_id: str, topic: str, *, limit: int = 5) -> list[SearchHit]:
        """Return the most relevant passages for a topic within one PDF."""
        from qdrant_client import models

        topic = topic.strip()
        if not topic or limit < 1:
            raise ValueError("Provide a topic and a positive result limit.")

        vector = next(self._embedding.embed([topic])).tolist()
        document_filter = models.Filter(must=[
            models.FieldCondition(key="document_id", match=models.MatchValue(value=document_id))
        ])
        with self._lock:
            response = self._client.query_points(
                collection_name=COLLECTION,
                query=vector,
                query_filter=document_filter,
                limit=limit,
                with_payload=True,
            )

        matches: list[SearchHit] = []
        for hit in response.points:
            payload = hit.payload or {}
            matches.append({
                "text": payload["text"],
                "page": payload["page"],
                "chunk_index": payload["chunk_index"],
                "score": hit.score,
            })
        return matches
