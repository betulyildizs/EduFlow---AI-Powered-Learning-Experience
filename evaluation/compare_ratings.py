"""
Compares your human ratings with the LLM judge's scores.

    python compare_ratings.py            # results/app_team
    python compare_ratings.py mock       # results/app_mock

Reads results/app_<name>/human_ratings.xlsx (filled in by you) and the judge scores in
questions.csv / feedback.csv. Writes results/app_<name>/judge_vs_human.csv and prints:
  - mean score: human vs judge
  - exact agreement (%): same score
  - within-1 agreement (%): scores differ by at most 1
  - items where human and judge differ by 2 or more (worth reading)
"""
import os
import sys

import pandas as pd

NAME = sys.argv[1] if len(sys.argv) > 1 else "team"
DIR = os.path.join("results", f"app_{NAME}")
xl = os.path.join(DIR, "human_ratings.xlsx")

judge_q = pd.read_csv(os.path.join(DIR, "questions.csv"))
judge_f = pd.read_csv(os.path.join(DIR, "feedback.csv"))
human_q = pd.read_excel(xl, sheet_name="Questions")
human_f = pd.read_excel(xl, sheet_name="Feedback")

rows, big = [], []
for human, judge, crits in [(human_q, judge_q, ["grounded", "answer_correct", "clarity", "difficulty_match"]),
                            (human_f, judge_f, ["feedback_correct", "feedback_helpful"])]:
    for c in crits:
        h = pd.to_numeric(human[c], errors="coerce")
        j = judge.loc[human["row_id"], c].reset_index(drop=True)
        ok = h.notna()
        if ok.sum() == 0:
            print(f"! {c}: no human scores yet")
            continue
        h, j2 = h[ok], j[ok]
        rows.append({"criterion": c, "n": int(ok.sum()),
                     "human_mean": round(h.mean(), 2), "judge_mean": round(j2.mean(), 2),
                     "exact_agreement_%": round(100 * (h == j2).mean(), 1),
                     "within_1_%": round(100 * ((h - j2).abs() <= 1).mean(), 1)})
        for i in h.index[(h - j2).abs() >= 2]:
            big.append({"criterion": c, "question": human.loc[i, "question"],
                        "human": int(h[i]), "judge": int(j2[i]),
                        "comment": human.loc[i, "comment"]})

if not rows:
    raise SystemExit(f"No scores found in {xl} yet – fill in the score columns and save the file.")
res = pd.DataFrame(rows)
res.to_csv(os.path.join(DIR, "judge_vs_human.csv"), index=False)
print(res.to_string(index=False))
if big:
    print(f"\n{len(big)} items where human and judge differ by >= 2:")
    for b in big:
        print(f"- [{b['criterion']}] human {b['human']} vs judge {b['judge']}: {b['question'][:90]}"
              + (f"  (comment: {b['comment']})" if isinstance(b['comment'], str) else ""))
else:
    print("\nNo item differs by 2 or more.")
