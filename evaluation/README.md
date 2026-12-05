# EduFlow – Evaluation

This folder contains the evaluation pipeline for EduFlow. It measures the application's real backend
through the service contract, so different backend versions can be compared on identical cases.
Measured results: [RESULTS.md](RESULTS.md).

Owner: Gonca Yıldız (Evaluation)

## Contents

| File | Purpose |
|---|---|
| `run_eval_app.py` | Main evaluation script. Evaluates any backend that implements the EduFlow service contract (`extract_text`, `generate_summary`, `generate_quiz`, `evaluate_quiz`). |
| `team_adapter.py` | Runs the team's real backend (`backend/engine.py`) outside Streamlit for evaluation: replaces the Streamlit answer-key store with a dict (as in `tests/test_engine.py`), maps the evaluation `.env` to `LLM_API_KEY` / `LLM_BASE_URL` / `LLM_MODEL`, records token usage and model time from API responses, and retries and counts HTTP 429/503 errors. No team file is modified. |
| `make_rating_sheet.py`, `compare_ratings.py` | Human review: creates a blind rating sheet (10 questions, 10 feedback items, judge scores hidden, relevant slide text shown) and compares human scores with judge scores (mean, exact and within-1 agreement). |
| `judge.py` | LLM-as-judge prompts and scoring functions for summaries, quiz questions and feedback. |
| `llm.py` | Shared LLM client (OpenAI-compatible API): reads configuration, rate limiting, retries on HTTP 429/503, stops on daily quota errors. |
| `basic_prompting.py` | Approach 1 (baseline): basic zero-shot prompting. Same contract, transport, model and PDF extraction as the application; prompts and feedback logic are identical to the first backend version (commit `db8591b`). |
| `analyze_outputs.py` | Deterministic checks on generated outputs without an LLM: repeated questions across levels, position of the correct option, summary length per level, meta-commentary. |
| `materials.py` | Reads course material from PDF, PPTX or TXT. |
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
- `feedback_correct`, `feedback_helpful`: the student-facing feedback for each answer (the `feedback` field if the
  backend returns one, otherwise `explanation`), scored 1–5 by the judge

**4. Robustness**: invalid LLM outputs (e.g. malformed JSON, wrong number of questions, failed grounding
check) are regenerated up to 3 times and counted; regenerations done inside the backend and API retries
(HTTP 429/503, timeouts) are counted separately.

**5. Cost and latency**: wall-clock time of each service call; total tokens per summary / quiz (summed over all LLM calls,
including internal regenerations) taken from the API response `usage` field (`n/a` if the provider does not return it).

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
| `SERVICES` | `team` (real backend via `team_adapter.py`, default), `basic` (`basic_prompting.py`) or `mock` (`shared/mock_data.py`, pipeline test only) |
| `EDUFLOW_PATH` | repository root (default: parent folder of `evaluation/`) |
| `TEAM_MODEL` | model used by the backend during evaluation |
| `QUIZ_COUNT` | questions per quiz (default 5) |
| `EVAL_LEVELS` | levels to evaluate (default `Beginner,Intermediate,Advanced`) |
| `JUDGE_MIN_INTERVAL` | minimum seconds between calls to the same model (default 13, for free-tier limits) |

Generated content and judge scores are cached in `results/app_<SERVICES>/cache.json`; an interrupted
run continues from where it stopped. Delete this file to start a new run.

## Reproducing the reported results

The results in [RESULTS.md](RESULTS.md) were produced with the three SWE015 lecture PDFs in `data/materials/`
and these commands (run from this folder):

```bash
SERVICES=basic python run_eval_app.py              # approach 1 → results/app_basic/
SERVICES=team  python run_eval_app.py              # approach 2 → results/app_team/
python analyze_outputs.py results/app_basic results/app_team   # deterministic checks → output_checks.csv
```

Approach 2 was measured twice: before the fixes (backend commit `433a53d`) and after the fixes (commit `65fc675`);
for the second run the previous `results/app_team/` folder was renamed so that the cache was not reused.
The judge receives up to 60,000 characters of each material (the full document for the tested PDFs).

`measured_results/` holds the outputs of these runs:

| Folder | Run |
|---|---|
| `1_basic_prompting/` | Approach 1, basic prompting |
| `2_structured_adaptive/` | Approach 2 before the fixes (commit `433a53d`) |
| `3_structured_adaptive_fixed/` | Approach 2 after the fixes (commit `65fc675`) |

Each folder contains `summaries.csv`, `questions.csv`, `feedback.csv`, `summary.csv`, `output_checks.csv` and the
`cache.json` with all generated content and judge scores. In `summary.csv`, "model API only" times count only
the successful model request; rate-limit waits and retries are excluded.

## Human review

```bash
python make_rating_sheet.py          # results/app_team/human_ratings.xlsx
python compare_ratings.py            # judge vs human agreement
```

## Design choices

- **Same contract for every version.** Each backend version is evaluated by the same script through the
  same four functions, so results are directly comparable.
- **Judge model different from the generation model**, to reduce self-preference bias and to avoid sharing
  rate limits.
- **Batched judge calls** (all questions of one quiz, or 10 feedback items, per request) to stay within
  free-tier request limits.
- **Feedback simulation is deterministic** (question *i* → option *i* mod 4), so both systems receive the
  same answer pattern.
- **Answer keys are not exposed by `generate_quiz`** (as required by the contract); the evaluation reads
  `correct_index` from the `details` returned by `evaluate_quiz`.

## Limitations

- Judge scores are produced by an LLM and have not been validated against human ratings (the scripts for a
  blind human review are included but were not used for the reported results).
- If the judge and the generator use models from the same family, the judge may rate the generated output
  more favourably.
- The simulated student answers are deterministic and do not represent real student behaviour.
- Course materials are not included in the repository.

`.env`, `results/` and `data/materials/` are excluded by `.gitignore`. No API keys are stored in this repository.
