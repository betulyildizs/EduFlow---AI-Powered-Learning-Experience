"""
Creates a blind human-rating sheet from the results of run_eval_app.py.

    python make_rating_sheet.py            # uses results/app_team
    python make_rating_sheet.py mock       # uses results/app_mock

Output: results/app_<name>/human_ratings.xlsx
  - sheet "Questions": 10 randomly sampled quiz questions (judge scores hidden)
  - sheet "Feedback":  10 randomly sampled feedback explanations (judge scores hidden)
  - sheet "Rubric":    scoring guide
Fill in the empty score columns (1-5), save the file, then run compare_ratings.py.
"""
import os
import re
import sys

import pandas as pd

from materials import read_slides

N_QUESTIONS = 10
N_FEEDBACK = 10
STOP = set("the a an of to and or in on for is are was were be by with as at from that this which what "
           "how why who when does did do it its their they than then into about can not only most more "
           "following according".split())


def words(t):
    return {w for w in re.findall(r"[a-zçğıöşü]+", str(t).lower()) if len(w) > 3 and w not in STOP}


_slides = {}


def evidence(material, *texts, k=2):
    """The k slides that share the most words with the question/answer (shown to help the rater)."""
    if material not in _slides:
        path = os.path.join("data", "materials", material)
        _slides[material] = read_slides(path) if os.path.exists(path) else []
    q = set().union(*(words(t) for t in texts))
    ranked = sorted(_slides[material], key=lambda s: len(q & words(s[1])), reverse=True)[:k]
    return "\n\n".join(f"[{label}] {text[:700]}" for label, text in ranked if q & words(text))

NAME = sys.argv[1] if len(sys.argv) > 1 else "team"
DIR = os.path.join("results", f"app_{NAME}")
OUT = os.path.join(DIR, "human_ratings.xlsx")
SEED = 42  # fixed seed -> the same sample every time (reproducible)

if os.path.exists(OUT):
    raise SystemExit(f"{OUT} already exists – not overwriting your ratings. "
                     "Delete it first if you really want a new sheet.")

q = pd.read_csv(os.path.join(DIR, "questions.csv"))
f = pd.read_csv(os.path.join(DIR, "feedback.csv"))

q_sample = q.sample(n=min(N_QUESTIONS, len(q)), random_state=SEED).reset_index()
q_sheet = pd.DataFrame({
    "row_id": q_sample["index"],
    "material": q_sample["material"], "level": q_sample["level"],
    "question": q_sample["question"], "options": q_sample["options"],
    "answer_key": q_sample["answer"],
    "slide_evidence": [evidence(r.material, r.question, r.answer) for r in q_sample.itertuples()],
    "grounded": "", "answer_correct": "", "clarity": "", "difficulty_match": "",
    "comment": "",
})

f_sample = f.sample(n=min(N_FEEDBACK, len(f)), random_state=SEED).reset_index()
f_sheet = pd.DataFrame({
    "row_id": f_sample["index"],
    "material": f_sample["material"], "level": f_sample["level"],
    "question": f_sample["question"], "student_selected": f_sample["selected"],
    "correct_answer": f_sample["correct"], "explanation": f_sample["explanation"],
    "slide_evidence": [evidence(r.material, r.question, r.correct) for r in f_sample.itertuples()],
    "feedback_correct": "", "feedback_helpful": "", "comment": "",
})

rubric = pd.DataFrame([
    ["grounded", "5 = fully based on the material; 3 = partly / general knowledge; 1 = not in the material"],
    ["answer_correct", "5 = answer key is correct and the only correct option; 3 = arguable / two options could be right; 1 = wrong"],
    ["clarity", "5 = clear and unambiguous; 3 = understandable but vague wording; 1 = confusing"],
    ["difficulty_match", "5 = fits the level (Beginner = recall, Intermediate = understanding/application, "
                         "Advanced = analysis/comparison); 3 = somewhat off; 1 = clearly wrong level"],
    ["feedback_correct", "5 = explanation is factually correct; 3 = partly correct; 1 = wrong / misleading"],
    ["feedback_helpful", "5 = explains WHY, student learns from it; 3 = says right/wrong with little reason; 1 = no help"],
    ["", ""],
    ["slide_evidence", "The 2 slides that share the most words with the question/answer (automatic word match, "
                       "may miss the right slide). Use it to check the item against the material."],
    ["difficulty_match", "Optional – leave empty if you cannot judge it."],
    ["How to rate", "Read the course slides when needed. Rate each item 1-5 (whole numbers). "
                    "Use the comment column for errors you find – they are useful failure cases for the report."],
], columns=["criterion", "meaning"])

with pd.ExcelWriter(OUT) as w:
    q_sheet.to_excel(w, sheet_name="Questions", index=False)
    f_sheet.to_excel(w, sheet_name="Feedback", index=False)
    rubric.to_excel(w, sheet_name="Rubric", index=False)
print(f"Created {OUT}: {len(q_sheet)} questions, {len(f_sheet)} feedback items.")
