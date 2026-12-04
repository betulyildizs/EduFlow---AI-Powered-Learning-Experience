"""
Ana evaluation script'i.  Çalıştırma:  python run_eval.py

Hangi tutor ölçülecek? .env içinde TUTOR=...
  mock      -> sahte fonksiyonlar (script'i test etmek için)
  baseline  -> baseline_tutor.py (prompting-only, RAG yok)
  team      -> takımın asıl sistemi (tutor.py içindeki generate_quiz / grade_answer)

Girdi:
  data/materials/*.pptx|.pdf|.txt   -> test materyalleri
  data/student_answers.csv          -> grading testi için öğrenci cevapları
Çıktı (her tutor kendi klasörüne, karşılaştırma için):
  results/<TUTOR>/quiz_results.csv, grading_results.csv, summary.csv
"""
import glob
import importlib
import json
import os
import time

import pandas as pd

from judge import judge_feedback_batch, judge_quiz  # .env dosyasını da okur
from materials import read_material

TUTOR = os.getenv("TUTOR", "mock")
tutor = importlib.import_module({"mock": "mock_tutor", "baseline": "baseline_tutor",
                                 "team": "tutor"}[TUTOR])
PRICE_PER_1K_TOKENS = float(os.getenv("PRICE_PER_1K_TOKENS", "0"))
LEVELS = ["easy", "medium", "hard"]
OUT = os.path.join("results", TUTOR)
os.makedirs(OUT, exist_ok=True)
print(f"=== Tutor: {TUTOR} | Judge: {os.getenv('JUDGE_MODEL', 'mock')} ===")

# CACHE: yarıda kalırsa üretilenler kaybolmasın, tekrar çalıştırınca kaldığı yerden devam etsin.
# (Sıfırdan başlamak istersen results/<TUTOR>/cache.json dosyasını sil.)
CACHE_PATH = os.path.join(OUT, "cache.json")
cache = json.load(open(CACHE_PATH, encoding="utf-8")) if os.path.exists(CACHE_PATH) else {}


def save_cache():
    json.dump(cache, open(CACHE_PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---------- 1) Quiz generation + question quality ----------
materials = sorted(glob.glob("data/materials/*.pdf") + glob.glob("data/materials/*.txt")
                   + glob.glob("data/materials/*.pptx"))
if not materials:
    raise SystemExit("data/materials/ klasöründe PDF, TXT veya PPTX dosyası yok!")
print(f"{len(materials)} materyal bulundu: {[os.path.basename(m) for m in materials]}")

quiz_rows = []
for path in materials:
    text = read_material(path)
    for level in LEVELS:
        key = f"quiz|{os.path.basename(path)}|{level}"
        if key in cache:
            print(f"[Quiz] {os.path.basename(path)} – {level}: kayıttan alındı")
            quiz, latency = cache[key]["quiz"], cache[key]["latency"]
        else:
            print(f"[Quiz] {os.path.basename(path)} – {level}: üretiliyor...")
            t0 = time.perf_counter()
            quiz = tutor.generate_quiz(path, level)
            latency = time.perf_counter() - t0
            cache[key] = {"quiz": quiz, "latency": latency}
            save_cache()
        jkey = f"judge|{key}"
        if jkey in cache:
            all_scores = cache[jkey]
        else:
            print(f"   {len(quiz['questions'])} soru judge'a gönderiliyor...")
            all_scores = judge_quiz(text, quiz["questions"], level)
            cache[jkey] = all_scores
            save_cache()
        for q, scores in zip(quiz["questions"], all_scores):
            quiz_rows.append({
                "material": os.path.basename(path), "level": level,
                "question": q["question"], "options": q.get("options", ""),
                "answer": q["answer"],
                "quiz_latency_s": round(latency, 3), "quiz_tokens": quiz["tokens"],
                **scores,
            })
        pd.DataFrame(quiz_rows).to_csv(os.path.join(OUT, "quiz_results.csv"), index=False)
quiz_df = pd.DataFrame(quiz_rows)

# ---------- 2) Grading accuracy + feedback quality ----------
answers = pd.read_csv("data/student_answers.csv")
BATCH = 10
grade_rows = []
for b in range(0, len(answers), BATCH):
    chunk = answers.iloc[b:b + BATCH]
    print(f"[Grading] Cevap {b + 1}-{b + len(chunk)} / {len(answers)} sisteme soruluyor...")
    items = [{"question": r["question"], "correct_answer": r["correct_answer"],
              "student_answer": r["student_answer"]} for _, r in chunk.iterrows()]
    gkey = f"grade|{b}|{len(chunk)}"
    if gkey in cache:
        results, per_answer = cache[gkey]["results"], cache[gkey]["per_answer"]
    else:
        t0 = time.perf_counter()
        if hasattr(tutor, "grade_answers_batch"):          # baseline: tek çağrıda 10 cevap
            results = tutor.grade_answers_batch(items)
        else:                                               # takımın sistemi: tek tek
            results = [tutor.grade_answer(**it) for it in items]
        per_answer = (time.perf_counter() - t0) / len(items)
        cache[gkey] = {"results": results, "per_answer": per_answer}
        save_cache()
    for (_, r), g in zip(chunk.iterrows(), results):
        grade_rows.append({
            **r.to_dict(),
            "system_says_correct": g["is_correct"],
            "grading_right": bool(g["is_correct"]) == bool(r["is_correct"]),
            "feedback": g["feedback"], "grade_latency_s": round(per_answer, 3),
            "grade_tokens": g["tokens"],
        })

for b in range(0, len(grade_rows), BATCH):
    chunk = grade_rows[b:b + BATCH]
    print(f"[Feedback judge] {b + 1}-{b + len(chunk)} / {len(grade_rows)} değerlendiriliyor...")
    items = [{"question": x["question"], "correct_answer": x["correct_answer"],
              "student_answer": x["student_answer"], "tutor_feedback": x["feedback"]}
             for x in chunk]
    fkey = f"fbjudge|{b}|{len(chunk)}"
    if fkey not in cache:
        cache[fkey] = judge_feedback_batch(items)
        save_cache()
    for x, sc in zip(chunk, cache[fkey]):
        x.update(sc)
grade_df = pd.DataFrame(grade_rows)
grade_df.to_csv(os.path.join(OUT, "grading_results.csv"), index=False)

# ---------- 3) Summary table ----------
quizzes = quiz_df.drop_duplicates(["material", "level"])
right = grade_df[grade_df["is_correct"] == True]   # gerçekten doğru cevaplar
wrong = grade_df[grade_df["is_correct"] == False]  # gerçekten yanlış cevaplar
summary = {
    "Tutor": TUTOR,
    "Number of materials": len(materials),
    "Questions generated": len(quiz_df),
    "Avg grounded (1-5)": quiz_df["grounded"].mean(),
    "Avg answer key correct (1-5)": quiz_df["answer_correct"].mean(),
    "Avg clarity (1-5)": quiz_df["clarity"].mean(),
    "Avg difficulty match (1-5)": quiz_df["difficulty_match"].mean(),
    "Student answers tested": len(grade_df),
    "Grading accuracy (%)": 100 * grade_df["grading_right"].mean(),
    "  - correct answers recognised (%)": 100 * right["grading_right"].mean(),
    "  - wrong answers caught (%)": 100 * wrong["grading_right"].mean(),
    "Avg feedback correct (1-5)": grade_df["feedback_correct"].mean(),
    "Avg feedback helpful (1-5)": grade_df["feedback_helpful"].mean(),
    "Avg quiz generation time (s)": quizzes["quiz_latency_s"].mean(),
    "Avg grading time per answer (s)": grade_df["grade_latency_s"].mean(),
    "Avg tokens per quiz": quizzes["quiz_tokens"].mean(),
    "Avg cost per quiz ($)": quizzes["quiz_tokens"].mean() / 1000 * PRICE_PER_1K_TOKENS,
}
summary_df = pd.DataFrame(summary.items(), columns=["Metric", "Value"])
summary_df["Value"] = summary_df["Value"].apply(
    lambda v: round(v, 3) if isinstance(v, (int, float)) else v)
summary_df.to_csv(os.path.join(OUT, "summary.csv"), index=False)
print(summary_df.to_string(index=False))
print(f"\nSonuçlar: {OUT}/")
