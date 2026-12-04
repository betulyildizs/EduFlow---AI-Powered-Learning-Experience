"""
BASELINE tutor: "prompting-only" yaklaşım (RAG yok, fine-tuning yok).

Materyalin tamamı prompt'a konur ve LLM'den doğrudan quiz üretmesi / cevapları
puanlaması istenir. Takımın asıl sistemi (RAG'li) bununla karşılaştırılır
-> rapordaki "Alternative Methods" (R5) için ölçülmüş alternatif.

Model: .env içindeki TUTOR_MODEL (judge'dan FARKLI bir model olmalı).
"""
import json
import os

from llm import as_list, call_json
from materials import read_material

TUTOR_MODEL = os.getenv("TUTOR_MODEL", "gemini-3-flash-preview")

QUIZ_PROMPT = """You are a university teaching assistant. Using ONLY the course material below,
write a quiz of exactly 5 questions at {level} difficulty:
- 3 multiple-choice questions (4 options each, exactly one correct)
- 2 short-answer questions
Every question and answer must be based on the material.

Course material:
\"\"\"{material}\"\"\"

Answer ONLY in JSON:
{{"questions": [{{"question": "...", "type": "mcq", "options": ["...", "...", "...", "..."], "answer": "..."}},
               {{"question": "...", "type": "short", "options": [], "answer": "..."}}]}}"""

GRADE_PROMPT = """You are a university teaching assistant grading student answers.
For EACH item, decide if the student's answer is correct IN MEANING (different wording is fine),
and write short feedback (1-3 sentences) that explains WHY it is right or wrong.

Items:
{items}

Answer ONLY in JSON, in the same order:
{{"results": [{{"is_correct": true, "feedback": "..."}}, ...]}}"""


def generate_quiz(pdf_path: str, level: str) -> dict:
    material = read_material(pdf_path)
    out, tokens = call_json(QUIZ_PROMPT.format(level=level, material=material[:15000]),
                            TUTOR_MODEL, temperature=0.7)
    return {"questions": as_list(out, "questions"), "tokens": tokens}


def grade_answers_batch(items: list) -> list:
    """items: [{question, correct_answer, student_answer}, ...] -> tek API çağrısı.
    Free tier kotası için toplu puanlama."""
    out, tokens = call_json(GRADE_PROMPT.format(
        items=json.dumps(items, ensure_ascii=False, indent=1)), TUTOR_MODEL)
    per_item = tokens // max(len(items), 1)
    return [{"is_correct": bool(r["is_correct"]), "feedback": r["feedback"], "tokens": per_item}
            for r in as_list(out, "results")]


def grade_answer(question: str, correct_answer: str, student_answer: str) -> dict:
    return grade_answers_batch([{"question": question, "correct_answer": correct_answer,
                                 "student_answer": student_answer}])[0]
