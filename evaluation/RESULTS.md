# Evaluation results

All numbers below come from our own runs of `run_eval_app.py` on 5 December 2026.
Raw per-item outputs (summaries, questions, answer keys, feedback texts, judge scores and judge reasons)
are in `measured_results/<approach>/`. Failure cases were found by reading these outputs.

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

## Deterministic output checks (no LLM)

Computed by `analyze_outputs.py` on the same outputs (`measured_results/*/output_checks.csv`).

| Check | 1. Basic prompting | 2. Structured adaptive + grounding |
|---|---|---|
| Cross-level near-duplicate question pairs ¹ | 12 | 2 |
| Summaries starting with meta-commentary ("Here is a concise study summary…") | 8 of 9 | 0 of 9 |
| Avg summary length, Beginner / Intermediate / Advanced (words) | 500 / 509 / 504 | 221 / 400 / 428 |
| Correct option at position 1 / 2 / 3 / 4 (45 questions) | 6 / 19 / 19 / 1 | 13 / 19 / 12 / 1 |

¹ Pairs of questions on the same material but for different levels with similar wording
(`difflib` ratio > 0.6) or an identical answer.

These checks show differences that the LLM judge did not reflect: with basic prompting the same
questions were often repeated across levels and summary length did not change with the level, while
the structured adaptive prompts produced level-dependent summary lengths (the Beginner length is within
the prompt's 180–250-word target; Intermediate and Advanced exceed their 220–300 and 250–350 targets).
Both approaches almost never placed the correct answer in the fourth position.

## Failure cases found by manual inspection

1. **Wrong answer key caused by slide layout (approach 2).** For "What two conditions must simultaneously
   be met for effective demand to exist…" (W3, Intermediate) the keyed answer was "A simple daily desire and
   the ability to pay". On the slide, "A Simple Daily Desire" is the heading of the column that is contrasted
   with effective demand ("desire alone carries no weight"); the correct answer is willingness and ability
   to pay. The extracted slide text places the two column headings next to the list, which the model
   misread. The judge scored this question's answer key 5/5.
2. **Factually wrong feedback (approach 2).** The feedback for the monopsony question (W4, Beginner) states
   that "Oligopoly and monopolistic competition describe structures with many buyers and sellers", whereas
   the material defines oligopoly as "few giants". The judge scored this feedback 5/5 for correctness.
3. **Formatting.** When an option ends with a full stop, the feedback text ends the quotation with `.".`
   (e.g. `Correct: "They fixed prices and outlawed price competition.".`).

Cases 1 and 2 show that the LLM judge can miss factual errors; its 5/5 scores should not be read as
proof of correctness.

## Observations

- The judge rated both approaches at or near the maximum on every quality criterion. Approach 2 scored
  higher on difficulty match (5.00 vs 4.82) and feedback helpfulness (5.00 vs 4.76) and lower on summary
  coverage (4.78 vs 5.00); all differences are at most 0.24 points on the 5-point scale. With this judge and
  a single run per approach, these differences are too small to conclude that one approach produces better
  quality (ceiling effect).
- The deterministic checks favour approach 2 on level adaptation (2 vs 12 repeated question pairs, summary
  length growing with the level, no meta-commentary), which the judge scores did not capture.
- The structured adaptive prompts used 18.7 % more tokens and 47.0 % more model time per quiz than basic prompting.
- The grounding check of approach 2 rejected no question on these materials (0 internal regenerations).
- Free-tier HTTP 503 ("high demand") errors occurred in both runs (1 and 2 requests) and were resolved by retrying.

## Limitations

- LLM-as-judge scores have not been validated against human ratings for these runs, and the judge missed
  at least two factual errors (see failure cases).
- Judge and generator are from the same model family (Gemini), which may favour the generated outputs.
- Feedback was judged on the student-facing text: approach 2 returns a `feedback` field that names the chosen
  and the correct option; approach 1 returns only `explanation`. The texts therefore differ in form, not only
  in quality.
- Each configuration was run once; results may vary between runs because generation is not deterministic.
- 3 materials from one subject (economics); other subjects and longer documents were not tested.
- Retrieval (topic-focused quizzes via Qdrant in the UI) was not part of this evaluation.
