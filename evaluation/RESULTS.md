# Evaluation results

All numbers below come from our own runs of `run_eval_app.py` on 5 December 2026.
Raw per-item outputs (summaries, questions, answer keys, feedback texts, judge scores and judge reasons)
are in `measured_results/<approach>/`. Failure cases were found by reading these outputs and checking
them against the lecture PDFs.

## Setup

| Item | Value |
|---|---|
| Generation model (both approaches) | `gemini-3.5-flash-lite` (Google, OpenAI-compatible endpoint, free tier) |
| Judge model | `gemini-3.1-flash-lite` (LLM-as-judge, temperature 0) |
| Test materials | 3 SWE015 lecture PDFs: *Convolutional Neural Networks* (42 pages), *Deep Learning for Computer Vision* (47 pages), *Neural Networks and Backpropagation* (42 pages) – not included in the repository |
| Text extraction | the application's own `extract_text` (pypdf); the judge receives up to 60,000 characters of the same material, i.e. each full document |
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
| Summary coverage (1–5) | 5.00 | 4.89 |
| Summary level fit (1–5) | 5.00 | 5.00 |
| Question grounded (1–5) | 5.00 | 5.00 |
| Answer key correct (1–5) | 5.00 | 5.00 |
| Question clarity (1–5) | 5.00 | 5.00 |
| Difficulty match (1–5) | 4.87 | 5.00 |
| Feedback correct (1–5) | 5.00 | 5.00 |
| Feedback helpful (1–5) | 4.82 | 5.00 |
| Grading / score / next-level consistency | 100% / 100% / 100% | 100% / 100% / 100% |
| Invalid quiz outputs (regenerated) | 1 | 0 |
| Quizzes failed after retries | 0 | 0 |
| Internal regenerations by the backend (grounding check) | – | 0 |
| Avg summary time, model API (s) | 7.12 | 7.85 |
| Avg quiz time, model API (s) | 6.64 | 9.86 |
| Avg tokens per summary | 8,536 | 8,511 |
| Avg tokens per quiz (5 questions) | 8,678 | 9,396 |
| API retries (HTTP 429/503/timeout) | 3 | 4 |

Time = duration of the successful model request only; rate-limit waits and retries are excluded.
Tokens = `usage.total_tokens` (input + output) reported by the API, summed over all calls of one request.

### Calculations

- Quiz tokens, approach 2 vs 1: (9,395.6 − 8,677.9) / 8,677.9 = **+8.3 %**
- Quiz time, approach 2 vs 1: (9.864 − 6.642) / 6.642 = **+48.5 %**
- Summary time, approach 2 vs 1: (7.852 − 7.118) / 7.118 = **+10.3 %**
- Summary tokens, approach 2 vs 1: (8,511.3 − 8,536.4) / 8,536.4 = **−0.3 %**

## Deterministic output checks (no LLM)

Computed by `analyze_outputs.py` on the same outputs (`measured_results/*/output_checks.csv`).

| Check | 1. Basic prompting | 2. Structured adaptive + grounding |
|---|---|---|
| Cross-level near-duplicate question pairs ¹ | 16 | 8 |
| Summaries starting with meta-commentary ("Here is a concise study summary…") | 7 of 9 | 0 of 9 |
| Avg summary length, Beginner / Intermediate / Advanced (words) | 497 / 472 / 460 | 258 / 439 / 443 |
| Correct option at position 1 / 2 / 3 / 4 (45 questions) | 7 / 22 / 14 / 2 | 10 / 23 / 11 / 1 |

¹ Pairs of questions on the same material but for different levels with similar wording
(`difflib` ratio > 0.6) or an identical answer.

These checks show differences that the LLM judge did not reflect:

- With basic prompting the same questions were often repeated across levels. For the CNN lecture, all
  three levels asked about the same five facts (depth experiment, vanishing gradient, three core ideas,
  26 parameters per feature map, max-pooling). Approach 2 halved the repeated pairs but did not remove them:
  each level is generated in a separate request, so the model does not know which questions it already
  asked (e.g. "why only the top two or three layers are unfrozen" appears at all three levels for the
  Deep Learning for Computer Vision lecture).
- With basic prompting summary length did not change with the level (≈ 460–500 words). With approach 2 the
  Beginner summary is clearly shorter (258 words) than Intermediate and Advanced (≈ 440 words).
- Both approaches almost never placed the correct answer in the fourth position (2 and 1 of 45), and about
  half of the correct answers are in the second position. A student could exploit this pattern.

## Failure cases found by manual inspection

1. **Invalid JSON output (approach 1).** The Advanced quiz for *Neural Networks and Backpropagation* was first
   returned as malformed JSON (`Expecting property name enclosed in double quotes: line 12 column 5`) and had to
   be regenerated. Basic prompting asks for a JSON array in free text; approach 2 produced no invalid output.
2. **Ambiguous distractor (approach 1).** "What does Stochastic Gradient Descent (SGD) use to estimate the gradient
   ∇C…?" (Neural Networks and Backpropagation, Advanced) keys "A random mini-batch" as the only correct answer
   and offers "A single randomly chosen training example per update" as a distractor. The lecture's optimizer table
   lists exactly this as "True SGD – one example", so the distractor is also correct according to the material.
   The judge scored the answer key 5/5.
3. **Claim not supported by the material (approach 2).** All three CNN summaries end with a conclusion that
   convolutional networks "overcome" / "circumvent" the vanishing gradient problem. The lecture does not say this:
   it presents the vanishing gradient problem as something that "we have to understand — and address", and
   explains the success of convnets by translation invariance, spatial hierarchies and fewer parameters.
   The claim comes from the "Main Takeaway / Synthesis" section that the structured prompt asks for. The judge
   scored all three summaries 5/5 for faithfulness.
4. **Feedback not aimed at the chosen option (approach 2).** For the max-pooling question (CNN, Advanced) the student
   chose "It forces all weights in the pooling window to share identical values", but the last sentence of the
   feedback explains a different distractor ("The distractor stating it preserves exact coordinates…"). The feedback
   names the chosen option but does not explain why that option is wrong. The judge scored helpfulness 5/5.
5. **Feedback that ignores the student's answer (approach 1).** Basic prompting returns one fixed `explanation` per
   question, so the same text is shown whether the student was right or wrong and whichever option was chosen.
6. **Formatting (both approaches).** LaTeX commands are glued to their argument (`\nablaC` instead of `\nabla C`)
   in three summaries (approach 1: Neural Networks Beginner and Intermediate; approach 2: Neural Networks Intermediate,
   twice), and one
   formula contains a stray comma (`\frac{\partial C}{\partial w^l_{j}}, =`, approach 1, Neural Networks Advanced).
   These do not render correctly in the UI.

Cases 2–4 show that the LLM judge can miss errors; its 5/5 scores should not be read as proof of correctness.

## Re-evaluation after fixes (approach 2, commit `65fc675`)

The failure cases above were reported to the team, and the backend was changed in three commits:
`7e23a33` (summary synthesis must only restate conclusions stated in the material; answer options are
shuffled in code after validation), `9b61c9d` (the quiz prompt asks for a short note per option, `option_notes`)
and `dda542f` (feedback for a wrong answer shows the note of the chosen option). Approach 2 was then measured
again with the same materials, models, judge and simulated answers (`measured_results/3_structured_adaptive_fixed/`).

| Metric | 2. Before fixes (`433a53d`) | 2. After fixes (`65fc675`) |
|---|---|---|
| Summary faithful / coverage / level fit (1–5) | 5.00 / 4.89 / 5.00 | 5.00 / 5.00 / 5.00 |
| Question grounded / answer key / clarity (1–5) | 5.00 / 5.00 / 5.00 | 5.00 / 5.00 / 5.00 |
| Difficulty match (1–5) | 5.00 | 4.87 |
| Feedback correct / helpful (1–5) | 5.00 / 5.00 | 5.00 / 4.69 |
| Invalid quiz outputs (regenerated) | 0 | 1 |
| Internal regenerations by the backend | 0 | 1 |
| Avg tokens per summary | 8,511 | 8,557 (+0.5 %) |
| Avg tokens per quiz (5 questions) | 9,396 | 11,236 (+19.6 %) |
| Correct option at position 1 / 2 / 3 / 4 | 10 / 23 / 11 / 1 | 11 / 12 / 9 / 13 |
| Cross-level near-duplicate question pairs | 8 | 10 |
| Avg summary length, B / I / A (words) | 258 / 439 / 443 | 247 / 439 / 528 |

Quiz tokens after the fixes are 29.5 % above basic prompting ((11,235.7 − 8,677.9) / 8,677.9). The average
includes one quiz that needed two backend calls (22,394 tokens). Model times are not compared here: the second
run had no rate-limit waits and ran at a different time of day, so the difference in time cannot be attributed
to the code change.

**Effect on each failure case**

| Failure case | Status after fixes |
|---|---|
| Correct answer almost never in position 4 | **Fixed.** 13 of 45 correct answers are now in position 4; the distribution is close to uniform (≈ 11 per position). |
| Feedback does not explain the chosen option (case 4) | **Mostly fixed.** For a wrong answer the feedback now states why the chosen option is wrong (e.g. "You chose … : Incorrect because global connections describe fully-connected layers rather than local receptive fields"). Exception: see new case B. |
| Summary claim not supported by the material (case 3) | **Partly fixed.** The CNN Beginner summary no longer makes the claim, but the Intermediate and Advanced syntheses still say convnets "circumvent" / "resolve" the unstable-gradient problem. The judge again scored them 5/5. |
| Repeated questions across levels | Not addressed by these fixes (8 → 10 pairs). |

**New failure cases after the fixes**

- **A. Wrong number of questions.** For *Convolutional Neural Networks*, Advanced, the backend returned 4 instead
  of 5 questions in both of its internal attempts; the quiz was only produced on the evaluator's second request.
  The longer output with per-option notes is a likely cause.
- **B. Option notes that only repeat the option.** In the same quiz the model filled `option_notes` with the option
  texts themselves, so the feedback reads "You chose X: X. The correct answer is Y: Y." without any explanation.
  The judge rated these 4 feedback items 2/5 for helpfulness, which explains most of the drop to 4.69. The
  validation does not check that a note differs from its option. In 13 of 45 items the note for the correct
  option also only repeats the option text.
- **C. Wrong number in a summary.** The CNN Advanced summary says max-pooling summarizes "local 20 × 20 (or 2 × 2)
  regions"; the lecture only uses 2 × 2 pooling regions. The judge scored this summary 5/5 for faithfulness.
- **D. Advanced summaries are longer.** Advanced summaries now average 528 words, well above the prompt's
  250–350-word target.

## User value: time to create a quiz

One team member (not a subject expert) created a 5-question multiple-choice quiz (question, 4 options,
answer key, one-sentence explanation) for *Deep Learning for Computer Vision* in two ways, timed with a stopwatch
on 5 December 2026:

| | Manual | EduFlow (approach 2, commit `65fc675`, Beginner) |
|---|---|---|
| Creating the quiz | 22 min (1,320 s) | 10 s (generation) |
| Checking the quiz against the PDF | included while writing | 6 min (reading, checking each answer in the PDF and answering) |
| **Total** | **22 min (1,320 s)** | **≈ 6 min 10 s (370 s)** |

- Time saved per quiz: (1,320 − 370) / 1,320 = **72 %** (≈ 16 minutes).
- Generation alone: 1,320 / 10 ≈ 132 times faster; the total including the human check is the fairer comparison.
- All 5 generated questions were correct when checked against the PDF. The application also produced an
  explanation and student-specific feedback per question and a level recommendation (Beginner → Intermediate),
  which the manual quiz does not have.
- The manual quiz had one missing answer-key line and distractors that were easy to rule out (e.g. "It converts a
  3D tensor into a text file"); the generated distractors were plausible (e.g. "The default is same padding…").

Limitations: one person, one quiz, one material (n = 1); the person is not a subject expert; the 6-minute check
also includes answering the quiz.

## Observations

- The judge rated both approaches at or near the maximum on every quality criterion. Approach 2 scored
  higher on difficulty match (5.00 vs 4.87) and feedback helpfulness (5.00 vs 4.82) and lower on summary
  coverage (4.89 vs 5.00); all differences are at most 0.18 points on the 5-point scale. With this judge and
  a single run per approach, these differences are too small to conclude that one approach produces better
  quality (ceiling effect).
- The deterministic checks favour approach 2 on level adaptation (8 vs 16 repeated question pairs, Beginner
  summaries about half as long, no meta-commentary), which the judge scores did not capture.
- Approach 2 was more robust: 0 vs 1 invalid quiz outputs.
- The structured adaptive prompts used 8.3 % more tokens and 48.5 % more model time per quiz than basic prompting.
  For summaries, token use was almost the same (−0.3 %) and model time was 10.3 % higher.
- Token counts are dominated by the input: each request sends the extracted lecture text (21,000–31,000 characters).
- The grounding check of approach 2 rejected no question on these materials (0 internal regenerations).
- Free-tier rate-limit / overload errors occurred in both runs (3 and 4 requests) and were resolved by retrying.

## Limitations

- LLM-as-judge scores have not been validated against human ratings for these runs, and the judge missed
  at least three errors (see failure cases).
- Judge and generator are from the same model family (Gemini), which may favour the generated outputs.
- Feedback was judged on the student-facing text: approach 2 returns a `feedback` field that names the chosen
  and the correct option; approach 1 returns only `explanation`. The texts therefore differ in form, not only
  in quality.
- Each configuration was run once; results may vary between runs because generation is not deterministic.
- 3 lecture PDFs from one course; text is extracted from slide-style PDFs, so the text order can be fragmented.
  Other subjects and much longer documents (over the application's 60,000-character limit) were not tested.
- Simulated answers follow a fixed pattern, not real students.
- Retrieval (topic-focused quizzes via Qdrant in the UI) was not part of this evaluation.
