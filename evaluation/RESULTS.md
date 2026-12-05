# Evaluation results

All numbers below come from our own runs of `run_eval_app.py` on 5 December 2026.
Raw per-item outputs (summaries, questions, answer keys, feedback texts, judge scores and judge reasons)
are in `measured_results/<approach>/`.

## Setup

| Item | Value |
|---|---|
| Generation model (both approaches) | `gemini-3.5-flash-lite` (Google, OpenAI-compatible endpoint, free tier) |
| Judge model | `gemini-3.1-flash-lite` (LLM-as-judge, temperature 0) |
| Test materials | 3 economics lecture slide decks (Economic Systems; Demand & Supply; Market Structures) – not included in the repository |
| Levels | Beginner, Intermediate, Advanced |
| Per approach | 9 summaries, 9 quizzes × 5 questions = 45 questions, 45 feedback items |
| Simulated answers | question *i* → option *i* mod 4 (same pattern for every approach) |

## Approaches compared

| # | Approach | Code |
|---|---|---|
| 1 | **Basic prompting (baseline)** – one-sentence zero-shot instructions, JSON array of questions | `evaluation/basic_prompting.py` (prompts identical to the first backend version, commit `db8591b`; same transport, model and extraction as the application) |
| 2 | **Structured adaptive prompting + grounding check (main)** – Bloom-level guides per level, `source_quote`, lexical grounding validation, regeneration with correction note, student-specific feedback text | team backend at commit `433a53d` |

The third approach in the report, retrieval-augmented generation (topic-focused quizzes), is implemented in
the application but was not part of this evaluation.

## Results

| Metric | 1. Basic prompting | 2. Structured adaptive + grounding |
|---|---|---|
| Summary faithful (1–5) | 5.00 | 5.00 |
| Summary coverage (1–5) | 5.00 | 4.78 |
| Summary level fit (1–5) | 5.00 | 5.00 |
| Question grounded (1–5) | 5.00 | 5.00 |
| Answer key correct (1–5) | 5.00 | 5.00 |
| Question clarity (1–5) | 5.00 | 5.00 |
| Difficulty match (1–5) | 4.82 | 5.00 |
| Feedback correct (1–5) | 5.00 | 5.00 |
| Feedback helpful (1–5) | 4.76 | 5.00 |
| Grading / score / next-level consistency | 100% / 100% / 100% | 100% / 100% / 100% |
| Invalid outputs regenerated / quizzes failed | 0 / 0 | 0 / 0 |
| Avg summary time, model API (s) | 5.51 | 4.73 |
| Avg quiz time, model API (s) | 5.33 | 7.84 |
| Avg tokens per summary | 3,384 | 3,271 |
| Avg tokens per quiz (5 questions) | 3,363 | 3,992 |
| API retries (HTTP 503) | 1 | 2 |

Time = duration of the successful model request only; rate-limit waits and retries are excluded.
Tokens = `usage.total_tokens` (input + output) reported by the API, summed over all calls of one request.

### Calculations

- Quiz tokens, approach 2 vs 1: (3,992 − 3,363) / 3,363 = **+18.7 %**
- Quiz time, approach 2 vs 1: (7.84 − 5.33) / 5.33 = **+47.0 %**
- Summary time, approach 2 vs 1: (4.73 − 5.51) / 5.51 = **−14.2 %**
- Summary tokens, approach 2 vs 1: (3,271 − 3,384) / 3,384 = **−3.3 %**

## Observations

- The judge rated both approaches at or near the maximum on every quality criterion. Approach 2 scored
  higher on difficulty match (5.00 vs 4.82) and feedback helpfulness (5.00 vs 4.76) and lower on summary
  coverage (4.78 vs 5.00); all differences are at most 0.24 points on the 5-point scale. With this judge and
  a single run per approach, these differences are too small to conclude that one approach produces better
  quality (ceiling effect).
- The structured adaptive prompts used 18.7 % more tokens and 47.0 % more model time per quiz than basic prompting.
- The grounding check of approach 2 rejected no question on these materials (0 internal regenerations).
- Free-tier HTTP 503 ("high demand") errors occurred in both runs (1 and 2 requests) and were resolved by retrying.

## Limitations

- LLM-as-judge scores have not been validated against human ratings for these runs.
- Judge and generator are from the same model family (Gemini), which may favour the generated outputs.
- Feedback was judged on the student-facing text: approach 2 returns a `feedback` field that names the chosen
  and the correct option; approach 1 returns only `explanation`. The texts therefore differ in form, not only
  in quality.
- Each configuration was run once; results may vary between runs because generation is not deterministic.
- 3 materials from one subject (economics); other subjects and longer documents were not tested.
- Retrieval (topic-focused quizzes via Qdrant in the UI) was not part of this evaluation.
