# Backend ownership

- Person 1: engine.py, llm_service.py, session.py, shared/, app.py; integration.
- Person 2: document.py; PDF extraction and retrieval extensions.
- Person 3: generation.py; prompts, summaries, quiz generation.
- Person 4: feedback.py; grading and adaptation.
- Person 5: evaluation/; test set, metrics, baseline comparison.
- Person 6: frontend/; UI and literature.

Public imports through shared.services and backend.engine remain unchanged. Do not change signatures, level values, question IDs, session state or schemas without leader agreement. The current contract supports MCQ only; short answers and retrieval/vector database are not implemented. Coordinate any extension before changing the contract. Each person should use a separate branch and PR, or coordinate non-overlapping edits and pull before work and before push. Mock and real modes remain unchanged.

Run `python -m unittest discover -s tests -v`. These tests use mocked LLM responses, not a live provider.
