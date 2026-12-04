# EduFlow – Evaluation

This folder contains the evaluation pipeline for EduFlow and a **basic-prompting baseline**
used as the comparison point for the main system.

Owner: Gonca Yıldız (Evaluation)

## Contents

| File | Purpose |
|---|---|
| `run_eval_app.py` | Main evaluation script. Evaluates any backend that implements the EduFlow service contract (`extract_text`, `generate_summary`, `generate_quiz`, `evaluate_quiz`). |
| `contract_baseline.py` | Baseline backend (basic prompting, no retrieval). Implements the same service contract, so it can be evaluated with the same script as the main system. |
| `judge.py` | LLM-as-judge prompts and scoring functions for summaries, quiz questions and feedback. |
| `llm.py` | Shared LLM client (OpenAI-compatible API): reads configuration, rate limiting, retries on HTTP 429/503, stops on daily quota errors. |
| `materials.py` | Reads course material from PDF, PPTX or TXT. |
| `run_eval.py`, `baseline_tutor.py`, `mock_tutor.py` | Earlier version of the pipeline that tests free-text answer grading with `data/student_answers.csv`. |
| `data/student_answers.csv` | 36 student answers (18 questions on three economics lectures; for each question one correct answer written in different words and one incorrect answer), labelled `is_correct`. |
| `env.example.txt` | Configuration template. Copy to `.env` and fill in the API key. |

## What is measured (`run_eval_app.py`)

For every course material and every level (Beginner, Intermediate, Advanced):

**1. Summary** (`generate_summary`) – scored 1–5 by the judge:
- `faithful`: every statement is supported by the material
- `coverage`: the main ideas of the material are included
- `level_fit`: language and depth match the target level

**2. Quiz questions** (`generate_quiz`) – scored 1–5 by the judge:
- `grounded`: the question is based on the material
- `answer_correct`: the answer key is correct according to the material
- `clarity`: the question is clear and unambiguous
- `difficulty_match`: the difficulty matches the target level

**3. Feedback** (`evaluate_quiz`) – a simulated student submits answers
(question *i* → option *i* mod number of options, which gives a mix of correct and incorrect answers):
- `is_correct_consistent`: `is_correct` equals `selected_index == correct_index`
- `score_consistent`: `score` equals 100 × correct / total
- `next_level_ok`: `next_level` follows the application rule (score ≥ 80 → level up, score < 50 → level down)
- `feedback_correct`, `feedback_helpful`: the explanation for each answer, scored 1–5 by the judge

**4. Cost and latency**: wall-clock time of each service call; token usage when the backend exposes a
`USAGE` dictionary (otherwise reported as `n/a`).

Output: `results/app_<SERVICES>/` → `summaries.csv`, `questions.csv`, `feedback.csv`, `summary.csv`
(per-item judge reasons are included in the CSV files).

## How to run

```bash
pip install -r requirements.txt
cp env.example.txt .env        # then add your API key
# put course material (PDF / PPTX / TXT) in data/materials/
python run_eval_app.py
```

Configuration (`.env`):

| Variable | Meaning |
|---|---|
| `OPENAI_API_KEY`, `OPENAI_BASE_URL` | API key and endpoint (OpenAI-compatible; e.g. Gemini's OpenAI-compatible endpoint) |
| `JUDGE_MODE` | `api` (real judge) or `mock` (random scores, for testing the pipeline only) |
| `JUDGE_MODEL` | model used as judge |
| `TUTOR_MODEL` | model used by the baseline backend |
| `SERVICES` | `baseline` (`contract_baseline.py`), `team` (the application's `shared/services.py`), `mock` (`shared/mock_data.py`) |
| `QUIZ_COUNT` | questions per quiz (default 5) |
| `EVAL_LEVELS` | levels to evaluate (default `Beginner,Intermediate,Advanced`) |
| `JUDGE_MIN_INTERVAL` | minimum seconds between calls to the same model (default 13, for free-tier limits) |

Generated content and judge scores are cached in `results/app_<SERVICES>/cache.json`; an interrupted
run continues from where it stopped. Delete this file to start a new run.

## Design choices

- **Same contract for all systems.** The baseline and the main system are evaluated by the same script
  through the same four functions, so their results are directly comparable.
- **Judge model different from the tutor model**, to reduce self-preference bias and to avoid sharing
  rate limits.
- **Batched judge calls** (all questions of one quiz, or 10 feedback items, per request) to stay within
  free-tier request limits.
- **Answer keys are not exposed by `generate_quiz`** (as required by the contract); the evaluation reads
  `correct_index` from the `details` returned by `evaluate_quiz`.

## Limitations

- Judge scores are produced by an LLM and have not yet been validated against human ratings.
- If the judge and the tutor use models from the same family, the judge may rate the tutor's output
  more favourably.
- The simulated student answers are deterministic and do not represent real student behaviour.
- The incorrect answers in `data/student_answers.csv` are clearly wrong; partially correct or ambiguous
  answers are not covered.
- Course materials are not included in the repository.

`.env`, `results/` and `data/materials/` are excluded by `.gitignore`. No API keys are stored in this repository.
