# Final Integration Status

> Development freeze: 5 December 2026.
>
> The integrated application includes real Gemini generation, PDF extraction,
> semantic retrieval, MCQ assessment, personalized feedback, adaptive learning,
> evaluation results and the final Warm Editorial interface.
>
> The development integration suite passed 45 unit tests.
> All 10 development pull requests were merged.
>
> The original development instructions below are retained for historical
> ownership, academic responsibilities and collaboration requirements.
> Baseline descriptions and pending implementation tasks below must not be
> interpreted as the current application status.
>
> For current setup, capabilities, architecture and limitations, use README.md.
> For measured model performance, use evaluation/RESULTS.md.
> For actual interfaces, inspect the current source code.
>
> Short-answer assessment and OCR are not implemented.
> Do not introduce new features during the final submission phase.
> Only approved documentation corrections and verified critical fixes are allowed.

---

# EduFlow – AI-Powered Learning Experience

## 1. Agent entry point

Read this file, README.md, backend/README.md, shared/contracts.py, shared/services.py, shared/state.py, the files owned by the requesting member and their callers/tests before editing. Inspect the current Git diff and branch; this guide describes the baseline at merge commit d37ed3c, not necessarily the latest working tree. The user must identify their member number or task. Implement only that member's scope. If an interface change is necessary, propose it to the leader and coordinate all affected modules; do not silently change contracts or overwrite another member's work. Do not commit, push or merge unless asked. Prefer minimal, readable, tested changes over new frameworks.

## 2. Project and course requirements

SWE015 – Introduction to Large Language Models, final group project, Topic 9: Personalized AI Tutor. Six members. Deadline: Sunday, 6 December 2026, 23:59. The application helps students turn uploaded course material into understandable summaries, quizzes and personalized feedback, adapting to their level. The final demo must accept genuinely new material, generate questions and give feedback on submitted answers. Measure question quality and feedback correctness. Mock screens alone do not satisfy the assignment.

The official course handout permits Streamlit, Gradio or a web frontend over FastAPI; our chosen implementation is Python + Streamlit with direct Python function calls. No separate REST server, React, account system or persistent database is planned. The external LLM connection is distinct from a custom REST API. Commercial or open-source LLMs are allowed; the leader selects and documents the actual model, provider and precision (if disclosed). PDF is our chosen input format. English UI; levels Beginner, Intermediate, Advanced. AI chat is not required and is out of current scope.

## 3. Architecture and baseline status

Flow: Streamlit Upload -> shared.services.extract_text -> backend.document -> material text -> shared.services.generate_summary / generate_quiz -> backend.generation -> backend.llm_service -> configured LLM -> validated quiz and summary -> backend.feedback -> score, explanations, recommendation and next level -> Results screen. In mock mode shared.services routes to shared.mock_data instead. backend.engine is the stable real-service facade. backend.session stores real answer keys in Streamlit session state. app.py owns page configuration and navigation. shared.state owns UI session defaults and resets.

Baseline has basic PDF extraction (pypdf), English summary prompting, validated four-option MCQ generation, deterministic MCQ grading, adaptive level recommendation, mock services and five starter screens. Six unit tests passed locally after the modular merge, including stubbed LLM calls and empty PDF rejection. This is NOT evidence of live LLM connectivity, real PDF extraction success, full UI operation, question quality or end-to-end readiness. No live LLM or UI smoke test confirmed at baseline. No RAG/chunking/embeddings/vector store, short-answer support, completed evaluation pipeline or real evaluation metrics yet. These are outstanding team responsibilities, not implemented features. Do not claim otherwise.

## 4. Repository map and ownership

| Member | Role | Owned files / directories |
|---|---|---|
| 1 | Team Leader / Integration | backend/engine.py, backend/llm_service.py, backend/session.py, shared/, app.py, requirements.txt, README.md, AGENTS.md, .env.example, .gitignore |
| 2 | Document Processing & Retrieval Engineer | backend/document.py; new document/retrieval helpers only with leader coordination |
| 3 | Quiz & Summary Generation Engineer | backend/generation.py |
| 4 | Feedback & Personalization Engineer | backend/feedback.py |
| 5 | Evaluation Engineer | evaluation/ (create evaluation scripts, fixtures and measured outputs) |
| 6 | Frontend / UI & Research | frontend/dashboard.py, frontend/upload.py, frontend/summary.py, frontend/quiz.py, frontend/results.py; frontend helpers/assets as needed |

All members may add dedicated tests for their component in tests/ (use distinct filenames). Coordinate edits to existing shared tests, dependencies, contracts, state, navigation and other members' files. Each member must own a real technical contribution, not just a report or slides. Keep registration Excel and final role table consistent with actual work. The original assignment table mentioned FastAPI; this architecture uses Streamlit and direct function calls instead. Update the role descriptions with the team so the final record is truthful.

## 5. Member-specific work instructions and acceptance criteria

### Member 1 – Leader / Integration
- Own integration, repository, setup, LLM transport/configuration, shared interface and session lifecycle. Choose one compatible LLM provider/model and test real mode using new public course material. Keep mock mode functional without credentials. Validate timeouts/errors and avoid exposing secrets. Ensure answer keys are session isolated and obsolete keys do not accumulate or leak across quiz/material changes; coordinate reset behavior.
- Coordinate Member 2/3 retrieval integration and Member 3/4/6 short-answer contract changes BEFORE implementation. Keep existing MCQ behavior backward compatible. Do not replace others' work; merge and verify it. Own the single launch command, reproducible setup and end-to-end tests.
- Done: clean setup, tests passing, working real upload-summary-quiz-feedback-adaptation flow, mock clearly labeled, no secrets, architecture matching code.
- Report: sections 1 (Problem and Scope), 8 (Team and Roles); coordinate section 4 with Member 2 and final report. Presentation/video: problem and target user, video 0:00–0:15, team roles.

### Member 2 – Document Processing & Retrieval
- Improve PDF extraction in backend/document.py. Preserve extract_text(bytes) -> str; validate empty/corrupt/scanned/oversized files and provide useful errors. Existing implementation rejects text over 60,000 characters and requires readable text; do not silently truncate. OCR is optional, not required.
- Implement lightweight chunking, embeddings and vector retrieval as assigned in the team's original role table, using public material and a small reproducible setup. Coordinate a retrieval helper contract with Members 1 and 3 so quiz generation actually uses retrieved text. Do not claim RAG if only extraction or chunking exists. Avoid heavyweight model downloads unless approved. If time forces simpler retrieval, agree and update registered scope honestly.
- Done: tests with actual text PDFs, invalid input, chunk boundaries and relevant retrieval; evidence that quiz context comes from uploaded material. Document limitations and source/provenance behavior.
- Report: section 4 (Technical Architecture). Video: architecture 0:30–0:50.

### Member 3 – Quiz & Summary Generation
- Improve backend/generation.py prompts to produce grounded, level-appropriate summaries and questions from material (or retrieved context agreed with Member 2). Keep output format validated, exact count, four distinct MCQ choices, valid correct index and explanation. Handle malformed JSON and model failures explicitly; do not silently return mock data in real mode.
- Own short-answer question generation as specified in the team role table. Current contract/UI supports MCQ only. Coordinate a typed question/answer schema and migration with Members 1, 4 and 6 before adding short answers. Preserve existing MCQ tests. Keep answer keys outside public question objects.
- Implement or measure a simple zero-shot prompting baseline with Member 5, alongside the structured/adaptive approach. Compare on the same materials and criteria.
- Done: level-aware summaries/questions, validated outputs, source-grounding checks, tests for valid and invalid responses, short-answer integration if approved and completed.
- Report: section 3 (Alternative Methods). Video: alternatives/model choice 0:15–0:30.

### Member 4 – Feedback & Personalization
- Improve backend/feedback.py. Validate complete answers and option ranges, calculate MCQ score deterministically, return per-question explanations and identify weak topics. Existing level rule: score >=80 increases one level, score <50 decreases one level, otherwise unchanged; clamp at Beginner/Advanced. Preserve rule unless leader approves a change. UI currently applies recommended level on user action.
- Coordinate short-answer grading and rubric with Members 1, 3 and 6. Treat student input as data; never let it override grading instructions. Validate model grading if used, provide meaningful feedback and handle ambiguous answers transparently.
- Done: tests for correct/incorrect answers, missing/invalid answers, threshold boundaries, recommendations and level changes; short-answer grading if approved and completed. Record at least one genuine failure/limitation.
- Report: section 5 (feedback/adaptation), section 7 (Limitations and Future Work). Video: live demo 0:50–1:40 (new upload, quiz, feedback and adaptation).

### Member 5 – Evaluation
- Build evaluation/ scripts and a labeled test set using public or team-authored material. Suggested files: test_cases.json, evaluate.py, results.csv, README.md; these are proposed, not existing implementations. Coordinate a test harness with leader if Streamlit session state is needed outside the UI.
- Measure question quality (grounding, factual correctness, clarity, correct-answer validity and difficulty fit), feedback correctness against reference answers, latency and cost per quiz where measurable. Human review is required for credible reference judgments; LLM-as-judge may supplement it, with rubric and limitations documented. Record model, settings, sample sizes, failures, raw outputs and run conditions. Compare a baseline and the chosen approach on identical cases. Measure user value (e.g., manual preparation time versus tool-assisted preparation time), explain formulas and denominators.
- Done: reproducible evaluation command, actual test data/results and metrics with evidence, no invented results. If cost/provider usage is unavailable, mark it unavailable rather than estimating as measured. Do not count mock responses or unit-test pass rates as model quality.
- Report: section 5 (metrics), section 6 (Gain and Value). Video: results/value 1:40–2:00.

### Member 6 – Frontend / UI & Research
- Improve the five Streamlit screens under frontend/. Keep render() entrypoints, English labels, stable service calls and shared state keys. app.py alone owns st.set_page_config and navigation. Use mock mode to work independently; never present mock outputs as actual analysis. Make upload, summary, quiz submission, feedback, recommended level and progress usable; handle empty/loading/error states, unique widget keys and responsive layout. Coordinate short-answer UI with Members 1, 3 and 4 before changing answer schemas.
- Research at least five verified academic papers relevant to tutoring, prompting, question generation, feedback, retrieval or evaluation. Verify titles, authors, venues and actual claims; record references and AI use.
- Done: complete mock UI walkthrough; assist real-mode smoke test, no broken navigation or state; verified literature and reference list.
- Report: section 2 (Literature Review), section 9 (References and AI Usage Statement). Presentation: literature and AI usage slide.

## 6. Stable integration contracts (current baseline)

```python
extract_text(pdf_bytes: bytes) -> str
generate_summary(text: str, level: Level) -> str
generate_quiz(text: str, level: Level, count: int = 2) -> list[Question]
evaluate_quiz(quiz: list[Question], answers: dict[str, int], level: Level) -> Feedback
```

Frontend calls shared.services, never backend internals. Level is Literal['Beginner','Intermediate','Advanced']. Question fields: id (str), prompt (str), options (list[str]), topic (str). MCQ answer mapping is question ID -> zero-based option index. Public questions omit correct_index and explanation; real generation stores those in backend.session._store(). Feedback fields: score (percentage 0–100), correct (int), total (int), details (list[dict]), recommendation (str), next_level (Level). Current detail keys: id, prompt, topic, selected_index, correct_index, is_correct, explanation. Exceptions are surfaced by UI. Mock supports 1–2 questions, real generation allows 1–10; UI requests 2. Do not increase UI count until both modes support it. shared.state defaults: level, material_text, filename, summary_text, quiz, feedback, quiz_version. Changing material or level resets outputs and increments quiz_version. Existing real key store is _real_answer_keys. No persistent storage. Do not change contracts without leader approval; short-answer support and retrieval require coordinated extensions, not unilateral edits.

## 7. Run, test and collaborate

Use existing Python environment or create a venv. From repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m streamlit run app.py
```

If PowerShell activation is blocked, direct interpreter invocation above avoids activation. Requirements at baseline: streamlit>=1.40,<2, pypdf>=5,<7, python-dotenv>=1,<2. Avoid unnecessary installations, large downloads or provider calls; ask before incurring cost. Mock is default. For real mode copy .env.example to local .env, set EDUFLOW_MODE=real, LLM_BASE_URL, LLM_API_KEY, LLM_MODEL. Current transport requires an OpenAI-compatible chat/completions endpoint; confirm compatibility rather than assuming every provider works. Never commit .env, credentials, virtual environments, large weights or confidential documents. Do not expose keys in logs/screenshots. No silent mock fallback in real mode.

Before starting: git status, then git pull --ff-only origin main on clean main. Members may use individual branches (recommended); if working directly on main, edit only owned files, stage only intended files, commit, pull --rebase origin main, resolve any conflicts with owners, rerun tests, then push. Never force-push or overwrite teammates' changes. If local edits exist, preserve them before updating. If using an existing pre-refactor checkout, integrate work into the new owned module rather than overwriting the modular structure. Leader approves shared changes. Keep commits focused. Run unit tests and relevant smoke tests; report what actually ran and what remains untested.

## 8. Academic completion checklist (official handout R1–R10)

- R1 working interactive application accepting new input; R2 live demo in video and class.
- R3 architecture diagram matching actual code, data flow, components, model name/provider/precision (mark undisclosed if necessary), external services and execution locations.
- R4 at least five verified academic sources.
- R5 at least three compared approaches, at least one alternative implemented or measured. Proposed comparison: zero-shot prompting baseline, structured/adaptive prompting, retrieval-augmented tutor. Distinguish implemented vs literature-only; justify model choice against quality, latency, cost and privacy.
- R6 measured results on a defined test set; R7 quantified user value with calculations.
- R8 accessible GitHub repository, README setup and single run command, requirements.txt, no keys or large weights.
- R9 role table aligned with registration Excel; each member owns technical work and report/presentation/video responsibilities. Confirm registration status Complete (not verified here).
- R10 AI usage table in report and slide in presentation: tool, purpose, project part, member(s), verification method. Record actual AI use throughout coding, debugging, research, writing and design. Every member must be able to explain the full project.

Four deliverables: report PDF, presentation PDF, two-minute video link, repository link. Every member submits individually by deadline and attends class presentation. Report first page: title, group number, team name, topic, all names/student IDs, repository/video links. Required headings in order: 1 Problem and Scope; 2 Literature Review; 3 Alternative Methods; 4 Technical Architecture; 5 Implementation and Results; 6 Gain and Value; 7 Limitations and Future Work (at least one failure example); 8 Team and Roles; 9 References and AI Usage Statement. Presentation covers the same core items, live demo and AI usage. Video shows architecture, literature/alternatives, value and live demo; aim for two different inputs including a difficult case, within 2 minutes. Verify video/repo access for instructor. Grading is 0/50/100; missing working demo/deliverables, late submission, missing registration/role table, plagiarism or fabricated results/references can cause 0. Missing or partial academic requirements or undeclared AI use can cap grade at 50. No grade guarantee.

## 9. Definition of done for agents

For each task: state the member/ownership, inspect actual code, make minimal changes, add targeted tests, execute available tests, report exact changed files, commands/results, limitations and integration dependencies. Update documentation when behavior changes with leader approval. Never invent measurements, references, live test results or completion status. Label mock/stub outputs explicitly. Do not silently change registered scope. The real final application must be verified with new material and actual LLM output. If a dependency or credential is missing, report the blocker and use controlled test doubles only for unit tests. Do not claim final readiness until the leader completes real end-to-end verification.
