"""
Deterministic checks on generated outputs (no API calls), to complement the LLM judge.

    python analyze_outputs.py results/app_basic results/app_team

For each results folder:
  - cross-level near-duplicates: pairs of questions on the same material but for different
    levels whose wording is similar (difflib ratio > 0.6) or whose answer is identical
    -> high values mean the level adaptation produced the same questions for different levels
  - position of the correct option (0-3) -> a skewed distribution lets students guess
  - summary length in words per level, and summaries that start with meta-commentary
    ("Here is ...")
Writes <folder>/output_checks.csv and prints a comparison table.
"""
import difflib
import itertools
import os
import sys

import pandas as pd

THRESHOLD = 0.6


def check(folder):
    q = pd.read_csv(os.path.join(folder, "questions.csv"))
    s = pd.read_csv(os.path.join(folder, "summaries.csv"))
    pairs = 0
    for _, g in q.groupby("material"):
        for a, b in itertools.combinations(list(g.itertuples()), 2):
            if a.level == b.level:
                continue
            similar = difflib.SequenceMatcher(None, a.question.lower(), b.question.lower()).ratio()
            if similar > THRESHOLD or a.answer.strip().lower() == b.answer.strip().lower():
                pairs += 1
    positions = [o.split(" | ").index(a) if a in o.split(" | ") else None
                 for o, a in zip(q["options"], q["answer"])]
    pos = pd.Series(positions).value_counts().reindex(range(4), fill_value=0)
    words = s["summary"].str.split().str.len()
    meta = s["summary"].str.strip().str.lower().str.startswith("here is").sum()
    out = {
        "Questions": len(q),
        "Cross-level near-duplicate pairs": pairs,
        "Correct option at position 1/2/3/4": "/".join(str(int(v)) for v in pos.values),
        "Summaries starting with meta-commentary": f"{int(meta)} of {len(s)}",
    }
    for level in ["Beginner", "Intermediate", "Advanced"]:
        out[f"Avg summary words – {level}"] = round(words[s["level"] == level].mean())
    pd.DataFrame(out.items(), columns=["Check", "Value"]).to_csv(
        os.path.join(folder, "output_checks.csv"), index=False)
    return out


if __name__ == "__main__":
    folders = sys.argv[1:] or ["results/app_basic", "results/app_team"]
    table = pd.DataFrame({os.path.basename(f.rstrip("/")): check(f) for f in folders})
    print(table.to_string())
