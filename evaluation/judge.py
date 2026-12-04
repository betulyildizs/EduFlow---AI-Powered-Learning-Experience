"""
LLM-as-judge: üretilen soruları ve feedback'leri puanlar.

JUDGE_MODE=mock  -> API çağırmaz, rastgele puan verir (script'i test etmek için)
JUDGE_MODE=api   -> OpenAI-uyumlu bir API çağırır (OpenAI, Gemini'nin OpenAI-uyumlu
                    endpoint'i vb.). .env dosyasına OPENAI_API_KEY, OPENAI_BASE_URL,
                    JUDGE_MODEL yaz.
"""
import json
import os
import random

from llm import as_list, call_json  # .env dosyasını da okur

JUDGE_MODE = os.getenv("JUDGE_MODE", "mock")

QUIZ_PROMPT = """You are an expert teacher evaluating AI-generated quiz questions.

Course material (excerpt):
\"\"\"{material}\"\"\"

Intended difficulty: {level}

Questions (JSON list, each with question, options, answer key):
{questions}

For EACH question, in the same order, score each criterion from 1 (very poor) to 5 (excellent):
- grounded: Is the question based on the material above?
- answer_correct: Is the answer key correct according to the material?
- clarity: Is the question clear and unambiguous?
- difficulty_match: Does the difficulty match the intended level?

Answer ONLY in JSON:
{{"scores": [{{"grounded": n, "answer_correct": n, "clarity": n, "difficulty_match": n, "reason": "..."}}, ...]}}"""

FEEDBACK_PROMPT = """You are an expert teacher evaluating feedback that an AI tutor gave students.

Items (JSON list, each with question, correct_answer, student_answer, tutor_feedback):
{items}

For EACH item, in the same order, score from 1 (very poor) to 5 (excellent):
- feedback_correct: Is the feedback factually correct?
- feedback_helpful: Does it explain WHY and help the student learn?

Answer ONLY in JSON:
{{"scores": [{{"feedback_correct": n, "feedback_helpful": n, "reason": "..."}}, ...]}}"""


def _call_llm(prompt: str) -> dict:
    out, _ = call_json(prompt, os.environ["JUDGE_MODEL"])
    return out


SUMMARY_PROMPT = """You are an expert teacher evaluating AI-generated study summaries.

Course material (excerpt):
\"\"\"{material}\"\"\"

Summaries (JSON list, each with the target student level and the summary):
{items}

For EACH summary, in the same order, score from 1 (very poor) to 5 (excellent):
- faithful: Is every statement supported by the material (no invented facts)?
- coverage: Does it cover the main ideas of the material?
- level_fit: Are language and depth right for the target level?

Answer ONLY in JSON:
{{"scores": [{{"faithful": n, "coverage": n, "level_fit": n, "reason": "..."}}, ...]}}"""


def judge_summary_batch(material: str, items: list) -> list:
    """items: [{level, summary}, ...] – aynı materyalin özetleri tek çağrıda."""
    if JUDGE_MODE == "mock":
        return [{"faithful": random.randint(3, 5), "coverage": random.randint(2, 5),
                 "level_fit": random.randint(3, 5), "reason": "mock"} for _ in items]
    out = _call_llm(SUMMARY_PROMPT.format(material=material[:15000],
                                          items=json.dumps(items, ensure_ascii=False, indent=1)))
    return as_list(out, "scores")


def judge_quiz(material: str, questions: list, level: str) -> list:
    """Bir quiz'in TÜM sorularını tek API çağrısında puanlar (kota tasarrufu)."""
    if JUDGE_MODE == "mock":
        return [{k: random.randint(3, 5) for k in
                 ["grounded", "answer_correct", "clarity", "difficulty_match"]} | {"reason": "mock"}
                for _ in questions]
    qs = [{"question": q["question"], "options": q.get("options", ""), "answer": q["answer"]}
          for q in questions]
    out = _call_llm(QUIZ_PROMPT.format(material=material[:15000], level=level,
                                       questions=json.dumps(qs, ensure_ascii=False, indent=1)))
    return as_list(out, "scores")


def judge_feedback_batch(items: list) -> list:
    """items: [{question, correct_answer, student_answer, tutor_feedback}, ...] – tek çağrı."""
    if JUDGE_MODE == "mock":
        return [{"feedback_correct": random.randint(3, 5),
                 "feedback_helpful": random.randint(2, 5), "reason": "mock"} for _ in items]
    out = _call_llm(FEEDBACK_PROMPT.format(items=json.dumps(items, ensure_ascii=False, indent=1)))
    return as_list(out, "scores")
