# EduFlow - Backend Architecture

The backend implements the real AI-powered learning workflow.

## Components and Ownership

| Component | Responsibility | Owner |
|---|---|---|
| engine.py | Public backend service facade | Member 1 |
| llm_service.py | LLM transport and configuration | Member 1 |
| session.py | Session-isolated answer keys | Member 1 |
| document.py | PDF extraction, chunking, embeddings and retrieval | Member 2 |
| generation.py | Level-aware summaries and validated quiz generation | Member 3 |
| feedback.py | Deterministic grading and adaptive recommendations | Member 4 |

Member 5 owns evaluation and comparative measurements.
Member 6 owns frontend development.

## Implemented Capabilities

- PDF extraction and input validation.
- Document chunking with overlapping passages.
- Local FastEmbed embeddings.
- In-memory Qdrant semantic retrieval.
- Full-document and topic-focused quiz generation.
- Gemini API integration.
- Level-aware summary and MCQ generation.
- Structured output and source-quote validation.
- Randomized answer positions.
- Session-isolated answer keys.
- Option-specific feedback.
- Deterministic scoring and adaptive level recommendations.

## Integration

The shared service layer provides access to real and mock implementations.
The application runs in Streamlit without a separate application API server.
Real mode does not silently substitute mock output when a provider call fails.

The current implementation supports multiple-choice questions.
Short-answer assessment and OCR are outside the implemented scope.

## Validation

From the repository root:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The development integration suite passed 45 unit tests.
Unit tests use controlled inputs and mocked LLM responses where applicable.
Separate live-provider and frontend integration tests were also performed.

See the root README and evaluation/RESULTS.md for measured results,
verification scope, and known limitations.

## Maintenance

Preserve the shared service contract and session isolation.
Coordinate changes with the integration owner.
Never commit API credentials, confidential PDFs or model weights.
