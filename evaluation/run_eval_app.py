"""
EduFlow uygulamasını FROZEN SERVICE CONTRACT üzerinden ölçer.
Aynı script hem baseline'ı hem takımın sistemini ölçer -> adil karşılaştırma.

    python run_eval_app.py

.env içinde:
  SERVICES=baseline   -> contract_baseline.py (basic prompting)
  SERVICES=team       -> takımın shared/services.py (repo kökü: EDUFLOW_PATH, varsayılan: bir üst klasör)
  SERVICES=mock       -> takımın shared/mock_data.py (sadece script testi için)
  QUIZ_COUNT=5        -> quiz başına soru sayısı
  EVAL_LEVELS=Beginner,Intermediate,Advanced

Her materyal x seviye için ölçülenler:
  1. Özet:  faithful / coverage / level_fit (judge, 1-5) + süre
  2. Quiz:  grounded / answer_correct / clarity / difficulty_match (judge, 1-5) + süre
  3. Feedback: simüle öğrenci cevapları gönderilir ->
       - grading tutarlılığı (is_correct, score doğru hesaplanmış mı)
       - seviye uyarlaması (next_level kurala uygun mu)
       - açıklamaların doğruluğu / faydası (judge, 1-5)
Çıktı: results/app_<SERVICES>/  (summaries.csv, questions.csv, feedback.csv, summary.csv)
"""
import glob
import importlib
import json
import os
import sys
import time
from contextlib import nullcontext

import pandas as pd

from judge import judge_feedback_batch, judge_quiz, judge_summary_batch  # .env okur
from materials import read_material

SERVICES = os.getenv("SERVICES", "baseline")
REPO = os.path.abspath(os.getenv("EDUFLOW_PATH", os.path.join(os.path.dirname(__file__), "..")))
if SERVICES == "baseline":
    svc = importlib.import_module("contract_baseline")
else:
    sys.path.insert(0, REPO)
    svc = importlib.import_module("shared.services" if SERVICES == "team" else "shared.mock_data")
    if SERVICES == "team" and svc.MODE != "real":
        raise SystemExit("Team evaluation requires EDUFLOW_MODE=real.")

if SERVICES == "team":
    from backend.session import evaluation_session
else:
    evaluation_session = nullcontext

LEVELS = os.getenv("EVAL_LEVELS", "Beginner,Intermediate,Advanced").split(",")
QUIZ_COUNT = int(os.getenv("QUIZ_COUNT", "5"))
ORDER = ["Beginner", "Intermediate", "Advanced"]
OUT = os.path.join("results", f"app_{SERVICES}")
os.makedirs(OUT, exist_ok=True)
CACHE_PATH = os.path.join(OUT, "cache.json")
cache = json.load(open(CACHE_PATH, encoding="utf-8")) if os.path.exists(CACHE_PATH) else {}


def save_cache():
    json.dump(cache, open(CACHE_PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def expected_next(level, score):
    """Uygulamanın kuralı (mock_data.next_level): >=80 yukarı, <50 aşağı."""
    i = ORDER.index(level)
    return ORDER[min(2, max(0, i + (1 if score >= 80 else -1 if score < 50 else 0)))]


def usage(kind):
    return getattr(svc, "USAGE", {}).get(kind, None)


print(f"=== Services: {SERVICES} | Judge: {os.getenv('JUDGE_MODEL', 'mock')} | "
      f"levels: {LEVELS} | {QUIZ_COUNT} soru/quiz ===")
materials = sorted(glob.glob("data/materials/*.pdf") + glob.glob("data/materials/*.txt")
                   + glob.glob("data/materials/*.pptx"))
if not materials:
    raise SystemExit("data/materials/ klasöründe PDF, TXT veya PPTX dosyası yok!")

sum_rows, q_rows, fb_rows = [], [], []
for path in materials:
    name = os.path.basename(path)
    # PDF ise uygulamanın kendi extract_text'i test edilir; PPTX/TXT bizim okuyucumuzla
    if path.endswith(".pdf"):
        t0 = time.perf_counter()
        text = svc.extract_text(open(path, "rb").read())
        extract_s = time.perf_counter() - t0
    else:
        text, extract_s = read_material(path), None
    # Both tutors and the judge receive the same bounded material.
    text = text[:15000]
    judge_text = text

    # ---------- 1) Özetler ----------
    summaries = []
    for level in LEVELS:
        key = f"summary|{name}|{level}"
        if key not in cache:
            print(f"[Özet] {name} – {level}")
            t0 = time.perf_counter()
            s = svc.generate_summary(text, level)
            cache[key] = {"summary": s, "latency": time.perf_counter() - t0,
                          "tokens": usage("summary")}
            save_cache()
        summaries.append((level, cache[key]))
    jkey = f"judge_summary|{name}"
    if jkey not in cache:
        print(f"   özetler judge'a gönderiliyor...")
        cache[jkey] = judge_summary_batch(judge_text, [{"level": lv, "summary": c["summary"]}
                                                       for lv, c in summaries])
        save_cache()
    for (level, c), sc in zip(summaries, cache[jkey]):
        sum_rows.append({"material": name, "level": level, "summary": c["summary"],
                         "latency_s": round(c["latency"], 3), "tokens": c["tokens"],
                         "extract_s": extract_s, **sc})

    # ---------- 2) Quiz + 3) Feedback ----------
    for level in LEVELS:
        key = f"quiz|{name}|{level}"
        if key not in cache:
            print(f"[Quiz] {name} – {level}")
            t0 = time.perf_counter()
            with evaluation_session():
                count = min(QUIZ_COUNT, 2) if SERVICES == "mock" else QUIZ_COUNT
                quiz = svc.generate_quiz(text, level, count)
                if len(quiz) != count:
                    raise ValueError(f"Expected {count} questions, received {len(quiz)}")
                q_lat = time.perf_counter() - t0
                q_tok = usage("quiz")
                answers = {q["id"]: i % len(q["options"]) for i, q in enumerate(quiz)}
                t0 = time.perf_counter()
                fb = svc.evaluate_quiz(quiz, answers, level)
                e_lat = time.perf_counter() - t0
            cache[key] = {"quiz": quiz, "answers": answers, "feedback": fb,
                          "quiz_latency": q_lat, "quiz_tokens": q_tok, "eval_latency": e_lat}
            save_cache()
        c = cache[key]
        quiz, fb = c["quiz"], c["feedback"]
        det = {d["id"]: d for d in fb["details"]}

        jq = f"judge_quiz|{name}|{level}"
        if jq not in cache:
            print(f"   {len(quiz)} soru judge'a gönderiliyor...")
            qs = [{"question": q["prompt"], "options": q["options"],
                   "answer": q["options"][det[q["id"]]["correct_index"]]} for q in quiz]
            cache[jq] = judge_quiz(judge_text, qs, level)
            save_cache()
        for q, sc in zip(quiz, cache[jq]):
            q_rows.append({"material": name, "level": level, "question": q["prompt"],
                           "options": " | ".join(q["options"]),
                           "answer": q["options"][det[q["id"]]["correct_index"]],
                           "quiz_latency_s": round(c["quiz_latency"], 3),
                           "quiz_tokens": c["quiz_tokens"], **sc})

        # Uygulamanın kendi hesabı tutarlı mı?
        n_correct = sum(d["is_correct"] for d in fb["details"])
        for q in quiz:
            d = det[q["id"]]
            fb_rows.append({
                "material": name, "level": level, "question": q["prompt"],
                "selected": q["options"][d["selected_index"]],
                "correct": q["options"][d["correct_index"]],
                "is_correct": d["is_correct"],
                "is_correct_consistent": d["is_correct"] == (d["selected_index"] == d["correct_index"]),
                "explanation": d["explanation"],
                "score": fb["score"],
                "score_consistent": abs(fb["score"] - 100 * n_correct / len(quiz)) <= 0.0500001,
                "next_level": fb["next_level"],
                "next_level_ok": fb["next_level"] == expected_next(level, fb["score"]),
                "eval_latency_s": round(c["eval_latency"], 3),
            })

# ---------- Feedback açıklamalarını judge'a gönder (10'arlı) ----------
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
summary = {
    "Services": SERVICES,
    "Materials x levels": f"{len(materials)} x {len(LEVELS)}",
    "Summary faithful (1-5)": S["faithful"].mean(),
    "Summary coverage (1-5)": S["coverage"].mean(),
    "Summary level fit (1-5)": S["level_fit"].mean(),
    "Avg summary time (s)": S["latency_s"].mean(),
    "Questions generated": len(Q),
    "Question grounded (1-5)": Q["grounded"].mean(),
    "Answer key correct (1-5)": Q["answer_correct"].mean(),
    "Question clarity (1-5)": Q["clarity"].mean(),
    "Difficulty match (1-5)": Q["difficulty_match"].mean(),
    "Avg quiz generation time (s)": quizzes["quiz_latency_s"].mean(),
    "Feedback items": len(F),
    "Grading consistent (%)": 100 * F["is_correct_consistent"].mean(),
    "Score consistent (%)": 100 * F.drop_duplicates(["material", "level"])["score_consistent"].mean(),
    "Next level follows rule (%)": 100 * F.drop_duplicates(["material", "level"])["next_level_ok"].mean(),
    "Feedback correct (1-5)": F["feedback_correct"].mean(),
    "Feedback helpful (1-5)": F["feedback_helpful"].mean(),
    "Avg evaluate time (s)": F.drop_duplicates(["material", "level"])["eval_latency_s"].mean(),
    "Avg tokens per summary": S["tokens"].mean() if S["tokens"].notna().any() else "n/a",
    "Avg tokens per quiz": quizzes["quiz_tokens"].mean() if quizzes["quiz_tokens"].notna().any() else "n/a",
}
out = pd.DataFrame(summary.items(), columns=["Metric", "Value"])
out["Value"] = out["Value"].apply(lambda v: round(v, 3) if isinstance(v, float) else v)
out.to_csv(os.path.join(OUT, "summary.csv"), index=False)
print(out.to_string(index=False))
print(f"\nSonuçlar: {OUT}/   (sıfırdan başlamak için {CACHE_PATH} dosyasını sil)")
