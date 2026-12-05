"""
BASELINE backend – "basic prompting" – EduFlow frozen service contract'ına uygun.

Kişi 1 bunu shared/services.py içinde mock yerine kullanabilir:
    from evaluation.contract_baseline import extract_text, generate_summary, generate_quiz, evaluate_quiz

Contract (README'deki "Frozen service contract"):
    extract_text(pdf_bytes) -> str
    generate_summary(text, level) -> str
    generate_quiz(text, level, count=2) -> list[Question]      # correct_index DIŞARI VERİLMEZ
    evaluate_quiz(quiz, answers, level) -> Feedback

Kota tasarrufu: her seçenek için açıklama quiz üretilirken birlikte üretilir ve saklanır.
Böylece evaluate_quiz ekstra LLM çağrısı yapmaz, ama feedback öğrencinin SEÇTİĞİ
seçeneğe özel olur. -> Quiz başına 1 LLM çağrısı, özet başına 1 LLM çağrısı.
"""
import io
import os
import uuid

try:  # evaluation/ klasöründen ya da repo kökünden import edilebilsin
    from llm import LAST_API_SECONDS, as_list, call_json
except ImportError:
    from evaluation.llm import LAST_API_SECONDS, as_list, call_json

MODEL = os.getenv("TUTOR_MODEL", "gemini-3-flash-preview")
LEVELS = ["Beginner", "Intermediate", "Advanced"]

# Cevap anahtarları servis içinde kalır (contract). id'ler uuid -> kullanıcılar karışmaz.
_KEYS: dict[str, dict] = {}
# Evaluation için: son çağrıların token kullanımı
USAGE = {"summary": 0, "quiz": 0, "evaluate": 0}
# Evaluation: API time of the last call (excludes rate-limit waits and retries)
API_SECONDS = {"summary": None, "quiz": None}

SUMMARY_PROMPT = """You are a university tutor. Summarise the course material below for a
{level} student.
- Beginner: simple language, main ideas only, short examples.
- Intermediate: key concepts with brief explanations and how they connect.
- Advanced: precise terminology, nuances, comparisons and implications.
Use ONLY the material. 150-250 words.

Course material:
\"\"\"{material}\"\"\"

Answer ONLY in JSON: {{"summary": "..."}}"""

QUIZ_PROMPT = """You are a university tutor. Using ONLY the course material below, write exactly
{count} multiple-choice questions for a {level} student
(Beginner = recall of main ideas, Intermediate = understanding and application,
Advanced = analysis, comparison and tricky distinctions).
Each question has exactly 4 options and exactly one correct option.
For EVERY option write a one-sentence explanation of why it is right or wrong.

Course material:
\"\"\"{material}\"\"\"

Answer ONLY in JSON:
{{"questions": [{{"prompt": "...", "topic": "...", "options": ["...", "...", "...", "..."],
                 "correct_index": 0, "option_explanations": ["...", "...", "...", "..."]}}]}}"""


def next_level(level: str, score: float) -> str:
    """Mock ile aynı kural: >=80 bir üst seviye, <50 bir alt seviye."""
    i = LEVELS.index(level)
    return LEVELS[min(2, max(0, i + (1 if score >= 80 else -1 if score < 50 else 0)))]


def extract_text(pdf_bytes: bytes) -> str:
    if not pdf_bytes:
        raise ValueError("Empty file")
    from pypdf import PdfReader
    text = "\n".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(pdf_bytes)).pages)
    if not text.strip():
        raise ValueError("No text found in PDF (scanned image?)")
    return text


def generate_summary(text: str, level: str) -> str:
    if not text.strip():
        raise ValueError("No material")
    out, tokens = call_json(SUMMARY_PROMPT.format(level=level, material=text[:15000]), MODEL)
    USAGE["summary"] = tokens
    API_SECONDS["summary"] = LAST_API_SECONDS[0]
    return out["summary"] if isinstance(out, dict) else str(out)


def generate_quiz(text: str, level: str, count: int = 2) -> list[dict]:
    if not text.strip():
        raise ValueError("No material")
    if not 1 <= count <= 10:
        raise ValueError("count must be 1-10")
    out, tokens = call_json(QUIZ_PROMPT.format(level=level, count=count, material=text[:15000]),
                            MODEL, temperature=0.7)
    USAGE["quiz"] = tokens
    API_SECONDS["quiz"] = LAST_API_SECONDS[0]
    quiz = []
    for q in as_list(out, "questions")[:count]:
        qid = uuid.uuid4().hex[:8]
        _KEYS[qid] = {"correct_index": int(q["correct_index"]),
                      "explanations": q.get("option_explanations", [])}
        quiz.append({"id": qid, "prompt": q["prompt"], "options": list(q["options"]),
                     "topic": q.get("topic", "")})
    return quiz


def evaluate_quiz(quiz: list[dict], answers: dict, level: str) -> dict:
    if not quiz or set(answers) != {q["id"] for q in quiz}:
        raise ValueError("Answer all questions")
    if any(not isinstance(answers[q["id"]], int) or not 0 <= answers[q["id"]] < len(q["options"])
           for q in quiz):
        raise ValueError("Invalid answer")
    details = []
    for q in quiz:
        key = _KEYS.get(q["id"])
        if key is None:
            raise ValueError("Unknown quiz – generate a new quiz")
        sel, cor = answers[q["id"]], key["correct_index"]
        exps = key["explanations"]
        sel_exp = exps[sel] if sel < len(exps) else ""
        cor_exp = exps[cor] if cor < len(exps) else ""
        explanation = (sel_exp if sel == cor else
                       f"{sel_exp} Correct answer: \"{q['options'][cor]}\". {cor_exp}").strip()
        details.append({"id": q["id"], "prompt": q["prompt"], "topic": q["topic"],
                        "selected_index": sel, "correct_index": cor, "is_correct": sel == cor,
                        "explanation": explanation})
    correct = sum(d["is_correct"] for d in details)
    score = 100 * correct / len(quiz)
    weak = sorted({d["topic"] for d in details if not d["is_correct"] and d["topic"]})
    recommendation = (f"Review these topics and retry: {', '.join(weak)}." if weak
                      else "Great work! Try a more challenging quiz.")
    USAGE["evaluate"] = 0
    return {"score": score, "correct": correct, "total": len(quiz), "details": details,
            "recommendation": recommendation, "next_level": next_level(level, score)}
