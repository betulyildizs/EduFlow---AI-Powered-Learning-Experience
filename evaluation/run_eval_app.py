"""
Evaluates EduFlow through its frozen service contract, so different backend versions are measured
with the same script, materials and judge.

    python run_eval_app.py

Settings (.env):
  SERVICES=basic      -> basic_prompting.py: zero-shot prompts of the first backend version
                         (same transport, model and extraction as the application)
  SERVICES=team       -> the team's real backend (backend/engine.py) via team_adapter.py;
                         EDUFLOW_PATH = repository root (default: parent folder)
  SERVICES=mock       -> shared/mock_data.py (pipeline test only)
  QUIZ_COUNT=5        -> questions per quiz
  EVAL_LEVELS=Beginner,Intermediate,Advanced

For every material x level:
  1. Summary:  faithful / coverage / level_fit (judge, 1-5) + latency + tokens
  2. Quiz:     grounded / answer_correct / clarity / difficulty_match (judge, 1-5) + latency + tokens
               invalid LLM outputs are regenerated (max 3 attempts) and counted
  3. Feedback: simulated answers are submitted ->
               grading consistency, score consistency, next_level rule,
               explanation correctness / helpfulness (judge, 1-5)
Output: results/app_<SERVICES>/ (summaries.csv, questions.csv, feedback.csv, summary.csv)
"""
import glob
import importlib
import json
import os
import sys
import time

import pandas as pd

from judge import judge_feedback_batch, judge_quiz, judge_summary_batch  # also loads .env
from materials import read_material

SERVICES = os.getenv("SERVICES", "team")
REPO = os.path.abspath(os.getenv("EDUFLOW_PATH", os.path.join(os.path.dirname(__file__), "..")))
if SERVICES == "basic":
    svc = importlib.import_module("basic_prompting")
elif SERVICES == "team":
    svc = importlib.import_module("team_adapter")   # real backend/engine.py, outside Streamlit
else:
    sys.path.insert(0, REPO)
    svc = importlib.import_module("shared.mock_data")

LEVELS = os.getenv("EVAL_LEVELS", "Beginner,Intermediate,Advanced").split(",")
QUIZ_COUNT = int(os.getenv("QUIZ_COUNT", "5")) if SERVICES != "mock" else 2
MAX_ATTEMPTS = 3
ORDER = ["Beginner", "Intermediate", "Advanced"]
OUT = os.path.join("results", f"app_{SERVICES}")
os.makedirs(OUT, exist_ok=True)
CACHE_PATH = os.path.join(OUT, "cache.json")
cache = json.load(open(CACHE_PATH, encoding="utf-8")) if os.path.exists(CACHE_PATH) else {}


def save_cache():
    json.dump(cache, open(CACHE_PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def expected_next(level, score):
    """Application rule (shared/mock_data.next_level): >=80 up, <50 down, clamped."""
    i = ORDER.index(level)
    return ORDER[min(2, max(0, i + (1 if score >= 80 else -1 if score < 50 else 0)))]


def usage(kind):
    return getattr(svc, "USAGE", {}).get(kind, None)


def llm_calls(kind):
    return getattr(svc, "LLM_CALLS", {}).get(kind, None)


def api_seconds(kind):
    """Model response time of the successful call (without rate-limit waits / retries)."""
    return getattr(svc, "API_SECONDS", {}).get(kind, None)


print(f"=== Services: {SERVICES} ({getattr(svc, 'MODEL', 'n/a')}) | Judge: "
      f"{os.getenv('JUDGE_MODEL', 'mock')} | levels: {LEVELS} | {QUIZ_COUNT} questions/quiz ===")
materials = sorted(glob.glob("data/materials/*.pdf") + glob.glob("data/materials/*.txt")
                   + glob.glob("data/materials/*.pptx"))
if not materials:
    raise SystemExit("No PDF, TXT or PPTX file in data/materials/")
print(f"{len(materials)} materials: {[os.path.basename(m) for m in materials]}")

sum_rows, q_rows, fb_rows = [], [], []
for path in materials:
    name = os.path.basename(path)
    # PDFs go through the system's own extract_text; PPTX/TXT through materials.py
    if path.endswith(".pdf"):
        t0 = time.perf_counter()
        text = svc.extract_text(open(path, "rb").read())
        extract_s = time.perf_counter() - t0
    else:
        text, extract_s = read_material(path), None
    judge_text = read_material(path)

    # ---------- 1) Summaries ----------
    summaries = []
    for level in LEVELS:
        key = f"summary|{name}|{level}"
        if key not in cache:
            print(f"[Summary] {name} – {level}")
            for attempt in range(1, MAX_ATTEMPTS + 1):
                t0 = time.perf_counter()
                try:
                    s = svc.generate_summary(text, level)
                    break
                except ValueError as e:
                    print(f"   invalid output ({e}) – attempt {attempt}/{MAX_ATTEMPTS}")
                    if attempt == MAX_ATTEMPTS:
                        raise
            cache[key] = {"summary": s, "latency": time.perf_counter() - t0,
                          "api_s": api_seconds("summary"),
                          "tokens": usage("summary"), "attempts": attempt}
            save_cache()
        summaries.append((level, cache[key]))
    jkey = f"judge_summary|{name}"
    if jkey not in cache:
        print("   summaries -> judge")
        cache[jkey] = judge_summary_batch(judge_text, [{"level": lv, "summary": c["summary"]}
                                                       for lv, c in summaries])
        save_cache()
    for (level, c), sc in zip(summaries, cache[jkey]):
        sum_rows.append({"material": name, "level": level, "summary": c["summary"],
                         "latency_s": round(c["latency"], 3), "api_s": c.get("api_s"),
                         "tokens": c["tokens"],
                         "extract_s": extract_s, **sc})

    # ---------- 2) Quiz + 3) Feedback ----------
    for level in LEVELS:
        key = f"quiz|{name}|{level}"
        if key not in cache:
            print(f"[Quiz] {name} – {level}")
            errors, quiz = [], None
            for attempt in range(1, MAX_ATTEMPTS + 1):
                t0 = time.perf_counter()
                try:
                    quiz = svc.generate_quiz(text, level, QUIZ_COUNT)
                    break
                except ValueError as e:          # malformed JSON / wrong format from the LLM
                    errors.append(str(e))
                    print(f"   invalid quiz output ({e}) – attempt {attempt}/{MAX_ATTEMPTS}")
            q_lat = time.perf_counter() - t0
            if quiz is None:
                cache[key] = {"failed": True, "errors": errors}
                save_cache()
            else:
                q_tok, q_api, q_calls = usage("quiz"), api_seconds("quiz"), llm_calls("quiz")
                # Simulated student: question i -> option (i mod #options): mix of right and wrong
                answers = {q["id"]: i % len(q["options"]) for i, q in enumerate(quiz)}
                t0 = time.perf_counter()
                fb = svc.evaluate_quiz(quiz, answers, level)
                e_lat = time.perf_counter() - t0
                cache[key] = {"quiz": quiz, "answers": answers, "feedback": fb,
                              "quiz_latency": q_lat, "quiz_api_s": q_api,
                              "quiz_tokens": q_tok, "quiz_llm_calls": q_calls, "eval_latency": e_lat,
                              "attempts": attempt, "errors": errors}
                save_cache()
        c = cache[key]
        if c.get("failed"):
            print(f"   [{name} – {level}] quiz generation failed {MAX_ATTEMPTS}x – skipped")
            continue
        quiz, fb = c["quiz"], c["feedback"]
        det = {d["id"]: d for d in fb["details"]}

        jq = f"judge_quiz|{name}|{level}"
        if jq not in cache:
            print(f"   {len(quiz)} questions -> judge")
            qs = [{"question": q["prompt"], "options": q["options"],
                   "answer": q["options"][det[q["id"]]["correct_index"]]} for q in quiz]
            cache[jq] = judge_quiz(judge_text, qs, level)
            save_cache()
        for q, sc in zip(quiz, cache[jq]):
            q_rows.append({"material": name, "level": level, "question": q["prompt"],
                           "options": " | ".join(q["options"]),
                           "answer": q["options"][det[q["id"]]["correct_index"]],
                           "quiz_latency_s": round(c["quiz_latency"], 3),
                           "quiz_api_s": c.get("quiz_api_s"),
                           "quiz_tokens": c["quiz_tokens"], "attempts": c.get("attempts", 1), **sc})

        n_correct = sum(d["is_correct"] for d in fb["details"])
        for q in quiz:
            d = det[q["id"]]
            fb_rows.append({
                "material": name, "level": level, "question": q["prompt"],
                "selected": q["options"][d["selected_index"]],
                "correct": q["options"][d["correct_index"]],
                "is_correct": d["is_correct"],
                "is_correct_consistent": d["is_correct"] == (d["selected_index"] == d["correct_index"]),
                "explanation": d.get("feedback") or d["explanation"],
                "score": fb["score"],
                "score_consistent": abs(fb["score"] - 100 * n_correct / len(quiz)) <= 0.05,
                "next_level": fb["next_level"],
                "next_level_ok": fb["next_level"] == expected_next(level, fb["score"]),
                "eval_latency_s": round(c["eval_latency"], 3),
            })

# ---------- Feedback explanations -> judge (10 per request) ----------
for b in range(0, len(fb_rows), 10):
    chunk = fb_rows[b:b + 10]
    fkey = f"judge_fb|{b}|{len(chunk)}"
    if fkey not in cache:
        print(f"[Feedback judge] {b + 1}-{b + len(chunk)} / {len(fb_rows)}")
        cache[fkey] = judge_feedback_batch([{"question": x["question"], "correct_answer": x["correct"],
                                             "student_answer": x["selected"],
                                             "tutor_feedback": x["explanation"]} for x in chunk])
        save_cache()
    for x, sc in zip(chunk, cache[fkey]):
        x.update(sc)

S, Q, F = pd.DataFrame(sum_rows), pd.DataFrame(q_rows), pd.DataFrame(fb_rows)
S.to_csv(os.path.join(OUT, "summaries.csv"), index=False)
Q.to_csv(os.path.join(OUT, "questions.csv"), index=False)
F.to_csv(os.path.join(OUT, "feedback.csv"), index=False)

quizzes = Q.drop_duplicates(["material", "level"])
quiz_keys = [k for k in cache if k.startswith("quiz|")]
per_quiz = F.drop_duplicates(["material", "level"])
summary = {
    "Services": SERVICES,
    "Model (services)": getattr(svc, "MODEL", "n/a"),
    "Model (judge)": os.getenv("JUDGE_MODEL", "mock"),
    "Materials x levels": f"{len(materials)} x {len(LEVELS)}",
    "Summary faithful (1-5)": S["faithful"].mean(),
    "Summary coverage (1-5)": S["coverage"].mean(),
    "Summary level fit (1-5)": S["level_fit"].mean(),
    "Avg summary time, wall clock incl. waits (s)": S["latency_s"].mean(),
    "Avg summary time, model API only (s)": S["api_s"].mean() if S["api_s"].notna().any() else "n/a",
    "Quiz requests": len(quiz_keys),
    "Quizzes failed after retries": sum(1 for k in quiz_keys if cache[k].get("failed")),
    "Invalid quiz outputs (regenerated)": sum(len(cache[k].get("errors", [])) for k in quiz_keys),
    "Internal regenerations by backend": sum(max(0, (cache[k].get("quiz_llm_calls") or 1) - 1)
                                             for k in quiz_keys if not cache[k].get("failed")),
    "Questions generated": len(Q),
    "Question grounded (1-5)": Q["grounded"].mean(),
    "Answer key correct (1-5)": Q["answer_correct"].mean(),
    "Question clarity (1-5)": Q["clarity"].mean(),
    "Difficulty match (1-5)": Q["difficulty_match"].mean(),
    "Avg quiz time, wall clock incl. waits (s)": quizzes["quiz_latency_s"].mean(),
    "Avg quiz time, model API only (s)": (quizzes["quiz_api_s"].mean()
                                          if quizzes["quiz_api_s"].notna().any() else "n/a"),
    "Feedback items": len(F),
    "Grading consistent (%)": 100 * F["is_correct_consistent"].mean(),
    "Score consistent (%)": 100 * per_quiz["score_consistent"].mean(),
    "Next level follows rule (%)": 100 * per_quiz["next_level_ok"].mean(),
    "Feedback correct (1-5)": F["feedback_correct"].mean(),
    "Feedback helpful (1-5)": F["feedback_helpful"].mean(),
    "Avg evaluate time (s)": per_quiz["eval_latency_s"].mean(),
    "Avg tokens per summary": S["tokens"].mean() if S["tokens"].notna().any() else "n/a",
    "Avg tokens per quiz": quizzes["quiz_tokens"].mean() if quizzes["quiz_tokens"].notna().any() else "n/a",
    "API retries (429/503/timeout)": getattr(svc, "RETRIES", {}).get("count", "n/a"),
}
out = pd.DataFrame(summary.items(), columns=["Metric", "Value"])
out["Value"] = out["Value"].apply(lambda v: round(v, 3) if isinstance(v, float) else v)
out.to_csv(os.path.join(OUT, "summary.csv"), index=False)
print(out.to_string(index=False))
print(f"\nResults: {OUT}/   (delete {CACHE_PATH} to start a fresh run)")
