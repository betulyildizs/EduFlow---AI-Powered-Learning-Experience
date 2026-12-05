# EduFlow - AI-Powered Learning Experience

**Learn smarter. Grow at your own pace.**

A personalized AI-powered learning platform that transforms uploaded course PDFs into level-adapted study summaries, grounded quizzes, personalized feedback, and adaptive learning recommendations.

![Python](https://img.shields.io/badge/Python-3.13-005B57)
![Streamlit](https://img.shields.io/badge/Streamlit-Frontend-005B57)
![Gemini](https://img.shields.io/badge/Google-Gemini-005B57)
![Qdrant](https://img.shields.io/badge/Qdrant-Vector%20Search-005B57)
![Tests](https://img.shields.io/badge/Unit%20Tests-45%20Passed-005B57)

**Course:** SWE015 - Introduction to Large Language Models
**Topic:** 9 - Personalized AI Tutor
**Project:** Final Group Project
**Team size:** 6 members

---

## 1. Project Overview

EduFlow addresses the challenge of studying lengthy course materials without personalized guidance. Traditional study methods often require students to manually summarize documents, prepare practice questions, and identify weaknesses.

EduFlow combines large language models, semantic retrieval, deterministic assessment, and adaptive learning to provide a personalized study experience based on the student's uploaded material and current proficiency level.

The application is implemented in Python and Streamlit, using direct Python service calls rather than a separate application API server.

## 2. Key Features

| Feature | Description |
|---|---|
| PDF Processing | Extract readable text from uploaded course PDFs |
| Personalized Summaries | Generate structured study notes adapted to proficiency |
| AI Quiz Generation | Generate validated four-option multiple-choice questions |
| Semantic Search | Retrieve relevant document passages using embeddings and Qdrant |
| Topic-Focused Quizzes | Generate questions from semantically retrieved material |
| Source References | Display retrieved PDF page numbers during focused generation |
| Personalized Feedback | Explain correct answers and the student's selected incorrect option |
| Adaptive Learning | Recommend an appropriate next proficiency level |
| Deterministic Assessment | Calculate quiz scores using validated answer keys |
| Mock and Real Modes | Support credential-free development and live Gemini generation |
| Warm Editorial UI | Provide a cohesive cream and petrol-green learning experience |

## 3. Application Workflow

1. Upload a readable course PDF.
2. Select Beginner, Intermediate, or Advanced.
3. Generate a personalized AI study summary.
4. Generate a full-document or topic-focused quiz.
5. Answer and submit the questions.
6. Review the score and personalized feedback.
7. Apply the recommended level and begin another learning cycle.

Real mode supports configurable quiz lengths. Mock mode supports up to two questions.

### Adaptive Learning Rules

| Quiz Score | Recommendation |
|---|---|
| 80% or higher | Increase proficiency by one level |
| 50% to below 80% | Retain the current level |
| Below 50% | Decrease proficiency by one level |

Recommendations are bounded by Beginner and Advanced. The student explicitly applies the recommended level through the Results page.

## 4. Technical Architecture

```mermaid
flowchart TD
    U[Student] --> UI[Streamlit Frontend]
    UI --> S[Shared Service Layer]
    S --> E[Backend Engine]
    E --> D[PDF Processing]
    D --> T[Extracted Course Material]
    T --> G[Summary and Quiz Generation]
    D --> C[Document Chunking]
    C --> F[FastEmbed Embeddings]
    F --> Q[In-Memory Qdrant Index]
    Q --> R[Semantic Retrieval]
    R --> G
    G --> L[LLM Service]
    L --> API[Google Gemini API]
    API --> G
    G --> V[Output and Grounding Validation]
    V --> K[Session-Isolated Answer Keys]
    V --> UI
    UI --> A[Feedback and Assessment]
    K --> A
    A --> N[Score and Level Recommendation]
    N --> UI
    S --> M[Mock Services - Development Mode]
```

### Architecture Components

| Component | Responsibility |
|---|---|
| Streamlit | User interface and navigation |
| Shared Services | Stable interface between UI and backend |
| PDF Processing | Text extraction, validation, chunking and retrieval |
| Generation | Level-aware prompts, structured output and quiz validation |
| LLM Service | Gemini API communication and error handling |
| Feedback | Deterministic scoring and personalized explanations |
| Session Management | Session-scoped learning state and answer keys |
| Evaluation | Independent comparative measurements and failure analysis |

### Execution Environment

- Frontend and application backend: local Python process.
- PDF extraction: local processing.
- Embedding inference: local CPU execution using FastEmbed.
- Vector retrieval: in-memory Qdrant.
- LLM inference: remote Google Gemini API.
- Model precision: not disclosed by the hosted API provider.
- Persistent database: not required.

## 5. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core implementation |
| Streamlit | Interactive application |
| Google Gemini | Summary and question generation |
| pypdf | PDF text extraction |
| FastEmbed | Semantic text embeddings |
| Qdrant | Vector similarity search |
| python-dotenv | Local environment configuration |
| unittest | Automated functional tests |
| Streamlit AppTest | Frontend integration verification |
| Git and GitHub | Version control and collaborative integration |

### Model Configuration

| Item | Value |
|---|---|
| Generation model | gemini-3.5-flash-lite |
| Model provider | Google |
| API interface | OpenAI-compatible endpoint |
| Evaluation judge | gemini-3.1-flash-lite |
| Embedding model | paraphrase-multilingual-MiniLM-L12-v2 |
| Model inference | Hosted Gemini API |
| Embedding inference | Local |

The Gemini model was selected for practical hosted inference, structured generation capability, availability, and suitability for the project's resource constraints. Its measured performance and limitations are reported in the evaluation documentation.

## 6. Installation and Setup

### Prerequisites

- Python 3.11-3.13, subject to dependency compatibility.
- Git.
- Internet access for dependency installation.
- A valid Gemini API key for real mode.
- Internet access for the initial embedding-model download and live Gemini requests.

Python 3.13 was used in the team's Windows development and integration environment.

### Clone the Repository

```bash
git clone https://github.com/betulyildizs/EduFlow---AI-Powered-Learning-Experience.git
cd EduFlow---AI-Powered-Learning-Experience
```

Repository access is required while the repository is private.

### Windows PowerShell Setup

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Run the copy command only during initial setup. Do not overwrite an existing configured .env file.

### macOS / Linux Setup

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
cp .env.example .env
```

### Configure Real AI Mode

Open the local .env file and configure:

```dotenv
EDUFLOW_MODE=real
LLM_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai
LLM_API_KEY=YOUR_GEMINI_API_KEY
LLM_MODEL=gemini-3.5-flash-lite
LLM_MIN_INTERVAL=0
```

Use a valid API key authorized for the configured model.

API availability, model access, quotas, and rate limits depend on the provider and the user's account.

Never commit the actual .env file or expose API credentials.

### Mock Mode

To explore the interface without an API key:

```dotenv
EDUFLOW_MODE=mock
```

Mock mode uses fixed sample outputs and is explicitly identified in the interface. It does not perform genuine AI analysis of uploaded material and does not constitute evidence of real model quality.

## 7. Run the Application

After completing installation and configuration, launch EduFlow with one command.

**Windows:**

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

**macOS / Linux:**

```bash
.venv/bin/python -m streamlit run app.py
```

Open:

http://localhost:8501

Virtual environment activation is not required when using these commands.

## 8. User Interface

EduFlow uses a custom Warm Editorial design system:

- Warm cream and vanilla surfaces.
- Cashmere sidebar.
- Petrol-green primary controls.
- Rounded cards and subtle shadows.
- Consistent typography and page hierarchy.
- Branded navigation and context indicators.
- Dynamic quiz progress.
- Score visualization driven by actual assessment results.

### Application Screens

| Screen | Purpose |
|---|---|
| Overview | Learning status and next-step navigation |
| Course Material | PDF upload and proficiency selection |
| Study Summary | Personalized AI-generated study notes |
| Practice Quiz | Full-document and topic-focused assessment |
| Results and Feedback | Score, answer explanations, and adaptive recommendation |

## 9. Alternative Methods

Three approaches were investigated in the project.

| Approach | Implementation and Evaluation Status |
|---|---|
| Basic zero-shot prompting | Implemented as an evaluation baseline and measured |
| Structured adaptive prompting with grounding checks | Implemented in the application and measured before and after quality improvements |
| Retrieval-augmented generation | Implemented for topic-focused quizzes and functionally tested; not included in the comparative quality benchmark |

The final application combines structured adaptive prompting with optional semantic retrieval.

Structured generation uses proficiency-specific instructions, validated quiz outputs, source-quote checks, randomized answer ordering, and option-specific explanations.

Semantic retrieval provides a focused alternative to supplying the full document as generation context.

## 10. Evaluation Results

The team conducted comparative evaluations on 5 December 2026 using three SWE015 lecture PDFs and three proficiency levels.

Each evaluated configuration included:

- 9 generated summaries.
- 9 quizzes.
- 45 multiple-choice questions.
- 45 feedback items.

The same generation and judge models were used across configurations.

### Comparative Results

| Metric | Basic Prompting | Structured Before Fixes | Structured After Fixes |
|---|---:|---:|---:|
| Summary faithfulness / 5 | 5.00 | 5.00 | 5.00 |
| Summary coverage / 5 | 5.00 | 4.89 | 5.00 |
| Summary level fit / 5 | 5.00 | 5.00 | 5.00 |
| Question grounding / 5 | 5.00 | 5.00 | 5.00 |
| Answer key correctness / 5 | 5.00 | 5.00 | 5.00 |
| Question clarity / 5 | 5.00 | 5.00 | 5.00 |
| Difficulty match / 5 | 4.87 | 5.00 | 4.87 |
| Feedback correctness / 5 | 5.00 | 5.00 | 5.00 |
| Feedback helpfulness / 5 | 4.82 | 5.00 | 4.69 |
| Cross-level near-duplicate pairs | 16 | 8 | 10 |
| Average tokens per summary | 8,536 | 8,511 | 8,557 |
| Average tokens per quiz | 8,678 | 9,396 | 11,236 |

Scores are LLM-as-judge measurements and should not be interpreted as proof of factual correctness.

### Correct Answer Distribution

| Configuration | Option A | Option B | Option C | Option D |
|---|---:|---:|---:|---:|
| Before fixes | 10 | 23 | 11 | 1 |
| After fixes | 11 | 12 | 9 | 13 |

Randomized answer ordering substantially reduced positional imbalance in the measured sample.

### Measured Improvements and Trade-offs

- Cross-level near-duplicate question pairs decreased from 16 to 10 compared with the basic baseline: a 37.5% reduction.
- Beginner summaries decreased from an average of 497 to 247 words: approximately 50.3% shorter.
- Final quiz token usage increased by approximately 29.5% compared with basic prompting.
- Personalized feedback became more specific in most inspected cases, but measured helpfulness decreased after the final changes.
- The judge exhibited a ceiling effect and missed several manually identified factual and pedagogical errors.

The final method is therefore not claimed to outperform the baseline on every metric.

Detailed results, measurement methodology, raw outputs, latency observations, failure cases, and limitations are available in:

- [Evaluation documentation](evaluation/README.md)
- [Measured results](evaluation/RESULTS.md)
- [Raw evaluation outputs](evaluation/measured_results/)

The lecture PDFs used for the benchmark are not distributed in this repository.

## 11. Testing and Validation

Run the automated unit test suite:

**Windows:**

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

**macOS / Linux:**

```bash
.venv/bin/python -m unittest discover -s tests -v
```

### Verified Development and Integration Results

| Verification | Result |
|---|---|
| Automated unit tests | 45 passed |
| Live Gemini answer scenarios | 20 passed |
| Python compilation | Passed |
| Automated frontend learning flow | Passed |
| Actual PDF extraction | Passed |
| PDF indexing and semantic retrieval | Passed |
| Live topic-focused quiz generation | Passed |
| Retrieved page reference display | Passed |
| Personalized feedback | Passed |
| Adaptive level synchronization | Passed |
| Final dashboard CTA and navigation | Passed |

The live answer test exercised five generated questions and all four answer options per question.

A semantic retrieval integration test used an actual perceptron course PDF:

- Extracted text: 2,809 characters.
- Retrieved passages: 5.
- Retrieved source pages: 1, 2, and 4.
- Generated topic-focused questions: 3.
- Quiz submission and adaptive recommendation: successful.

These tests demonstrate functional behavior on the tested inputs, not universal model accuracy.

The complete live frontend and retrieval flow was tested before the final visual redesign. Navigation and unit tests were repeated after that redesign. The automated PDF integration test supplied extracted material through application state; it did not simulate the browser's native file-picker dialog.

## 12. Repository Structure

```text
EduFlow/
|-- app.py
|-- README.md
|-- AGENTS.md
|-- requirements.txt
|-- .env.example
|-- .gitignore
|-- .streamlit/
|   `-- config.toml
|-- backend/
|   |-- document.py
|   |-- engine.py
|   |-- feedback.py
|   |-- generation.py
|   |-- llm_service.py
|   `-- session.py
|-- frontend/
|   |-- dashboard.py
|   |-- upload.py
|   |-- summary.py
|   |-- quiz.py
|   |-- results.py
|   `-- ui.py
|-- shared/
|   |-- contracts.py
|   |-- services.py
|   |-- state.py
|   `-- mock_data.py
|-- evaluation/
|   |-- README.md
|   |-- RESULTS.md
|   |-- basic_prompting.py
|   |-- run_eval_app.py
|   |-- team_adapter.py
|   |-- judge.py
|   |-- analyze_outputs.py
|   `-- measured_results/
`-- tests/
    |-- test_document.py
    |-- test_document_retrieval.py
    |-- test_engine.py
    |-- test_feedback.py
    |-- test_generation.py
    `-- test_mock.py
```

## 13. Team and Contributions

EduFlow was developed collaboratively by six team members.

| Member | Role | Technical Contribution |
|---|---|---|
| 1 - Betul | Team Leader / Integration | Architecture, LLM service, shared interfaces, session management, GitHub integration, validation and final UI design |
| 2 - Yaren | Document Processing and Retrieval | PDF validation, document chunking, embeddings and semantic retrieval |
| 3 - Sevval | Quiz and Summary Generation | Level-aware prompts, structured generation, validation, grounding and randomized options |
| 4 - Azize | Feedback and Personalization | Deterministic grading, option-specific feedback and adaptive recommendations |
| 5 - Gonca | Evaluation | Baseline implementation, comparative measurement, output analysis and failure investigation |
| 6 - Burak | Frontend and UI | Streamlit screens, workflow guidance, user interaction and feedback rendering |

The project uses shared service contracts and coordinated GitHub integration.

Full student names, IDs, academic responsibilities, and AI usage disclosures are documented in the final academic deliverables.

## 14. Limitations and Future Work

Current limitations include:

- Image-only scanned PDFs require OCR, which is not implemented.
- PDF extraction is limited to readable text and the application's 60,000-character limit.
- Complex PDF layouts may produce fragmented extraction.
- The application currently supports multiple-choice assessment, not short-answer grading.
- LLM-generated summaries can contain unsupported statements or numerical errors.
- Option-specific explanations can occasionally repeat the option text without providing useful reasoning.
- Question generation may require retries when the model returns malformed or incomplete output.
- Hosted inference depends on connectivity, provider availability, and API quotas.
- Cross-level question repetition has been reduced but not eliminated.
- Topic-focused retrieval has not been included in the comparative quality benchmark.
- Evaluation uses three lecture PDFs from one course, simulated answers, and an LLM judge.
- No persistent student history or long-term learning analytics is implemented.

Future work may include OCR, stronger factual validation, explanation-quality checks, human-rated evaluation, broader educational datasets, short-answer assessment, and measured retrieval-quality comparisons.

## 15. Security and Privacy

- API keys are configured locally through .env.
- Actual credentials must never be committed.
- PDF extraction and embedding-based retrieval run locally.
- Relevant extracted text is transmitted to the configured Gemini API for generation.
- Answer keys are maintained in session-scoped state rather than public quiz objects.
- The application does not require a persistent student database.
- Uploaded materials and learning state are processed within the current application session.

Users should avoid uploading confidential, personal, or sensitive documents to the hosted LLM workflow without appropriate authorization.

The application is an educational prototype and its generated content should be reviewed before being treated as authoritative.

## 16. Academic Transparency

EduFlow was developed as a university course project.

The team distinguishes functional verification from measured model quality and documents unsuccessful outputs alongside successful results.

AI-assisted development, research, design, and documentation contributions are disclosed in the final report and presentation according to the course requirements.

---

**EduFlow - AI-Powered Learning Experience**

Personalized learning through intelligent summaries, grounded practice, and meaningful feedback.
