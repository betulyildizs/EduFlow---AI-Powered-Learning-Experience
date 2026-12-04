# EduFlow — Streamlit frontend handoff v1

SWE015 Topic 9 Personalized AI Tutor. Deadline: 6 December 2026, 23:59.
This is a development starter, NOT the final working LLM application. No REST API server needed. Mock content is fixed and explicitly labeled, independent of uploaded PDF. Real PDF extraction and LLM services are pending.

## Setup (Python 3.11–3.13 recommended)
Windows PowerShell, from project root:
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```
macOS/Linux: use `.venv/bin/python` instead of `.\.venv\Scripts\python.exe`.
Test mock logic: `python -m unittest discover -s tests -v`.

## Team contract
Each frontend owner edits only their assigned frontend module. Keep `render()` without parameters. Use the shared session keys and import `shared.services`, never call an LLM directly or duplicate mock data. Do not call set_page_config in individual modules. Main navigation and shared files belong to leader. Branch from common base, open PR to main; do not push directly to main.

| Module | File | Interface |
|---|---|---|
| Dashboard | frontend/dashboard.py | current level and overview |
| Upload | frontend/upload.py | PDF bytes, level, material_text, filename |
| Summary | frontend/summary.py | material_text, level -> summary_text |
| Quiz | frontend/quiz.py | material_text, level -> quiz; answers -> feedback |
| Results | frontend/results.py | feedback -> score, explanation and next level |
| Evaluation | evaluation/ | independent test cases and measured results |

## Frozen service contract
`extract_text(pdf_bytes: bytes) -> str`
`generate_summary(text: str, level: Level) -> str`
`generate_quiz(text: str, level: Level, count: int = 2) -> list[Question]`
`evaluate_quiz(quiz: list[Question], answers: dict[str,int], level: Level) -> Feedback`
See shared/contracts.py and shared/mock_data.py for exact schemas. Indices are zero-based. Answers map question ID to option index. Correct answer keys stay in the service implementation; real backend must retain quiz answer keys per session and avoid mixing users. Mock supports at most two questions; real backend can support more once leader updates the agreed count. Levels: Beginner, Intermediate, Advanced. Score is percentage 0–100. Errors raise exceptions handled by UI. Changing material or level clears summary, quiz and feedback. No persistence beyond session.

## Acceptance criteria
All pages render; test upload, generate summary, generate quiz, answer and submit, view score and feedback, apply recommended level; check empty/error/loading states. Use unique widget keys and keep existing public service signatures. Frontend may improve design freely without changing shared state or contracts. Leader replaces mock imports in shared/services.py with real backend implementations.

## Instructor requirements beyond UI
Working live application with new material, summary, quiz, feedback and level adaptation; evaluate question quality and feedback correctness. At least 5 verified academic papers, compare 3 approaches and implement or measure at least one alternative, measure results/latency/cost and user value, record a failure case. Proposed baseline: basic prompting; main: structured adaptive prompting; third: RAG comparison. Report must contain all 9 specified headings, including team roles and AI usage. Presentation PDF with AI usage slide, two-minute narrated video with live demo on at least two inputs including a difficult case, repo README/requirements, no secrets or model weights. Every member owns technical work and submits individually. Verify registered team status Complete. Use actual measurements only. Maintain AI usage log with tool, purpose, component, member and verification. Optional chat excluded to prioritize requirements.

## Validation status
Python mock unit tests and syntax checks run locally; Streamlit UI and real LLM integration have not been run in this environment. Install dependencies and smoke-test UI before team distribution or final merge. This starter uses fixed example content and is not suitable as a final submission.

## Team Responsibilities & File Ownership

| Role | Responsible Files and Directories |
|---|---|
| Member 1 - Team Leader & Integration | `backend/engine.py`, `backend/llm_service.py`, `backend/session.py`, `shared/`, `app.py`, `README.md`, `requirements.txt` |
| Member 2 - Document Processing | `backend/document.py` |
| Member 3 - Quiz & Summary Generation | `backend/generation.py` |
| Member 4 - Feedback & Personalization | `backend/feedback.py` |
| Member 5 - Evaluation | `evaluation/` |
| Member 6 - Frontend & Research | `frontend/dashboard.py`, `frontend/upload.py`, `frontend/summary.py`, `frontend/quiz.py`, `frontend/results.py` |

### Collaboration Rules

- Pull the latest changes before starting development.
- Work within your assigned files and directories.
- Coordinate with the team leader before modifying shared contracts.
- Preserve existing function signatures and data structures.
- Use mock services until the real LLM integration is completed.
- Pull the latest changes before pushing your commits.
- Never commit API keys, .env files or virtual environments.
- Test your changes before committing.
- The team leader manages final integration and end-to-end testing.

