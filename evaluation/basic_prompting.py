"""
Approach 1 – basic (zero-shot) prompting baseline.

Implements the EduFlow service contract with the prompts and grading logic of the FIRST backend
version (commit db8591b: backend/generation.py and backend/feedback.py), so this baseline stays
reproducible after the backend moved to structured adaptive prompting.

Everything except the prompting is shared with the current application: the same LLM transport
(backend/llm_service.py, same system message and model) and the same PDF extraction
(backend/document.py). Usage, model time and retries are recorded by team_adapter.

    SERVICES=basic python run_eval_app.py
"""
import json
import uuid

import team_adapter as _ta  # loads .env, sets LLM_* variables, instruments the transport
from backend.document import extract_text  # noqa: F401  (same extraction as the application)
from backend.llm_service import _request
from shared.mock_data import next_level

MODEL = _ta.MODEL
USAGE, API_SECONDS, LLM_CALLS, RETRIES = _ta.USAGE, _ta.API_SECONDS, _ta.LLM_CALLS, _ta.RETRIES
_KEYS: dict = {}


def generate_summary(text, level):
    _ta._reset()
    try:
        return _request("Create a concise study summary in English with key concepts, adapted to the "
                        "student level.", text, level)
    finally:
        _ta._record("summary")


def generate_quiz(text, level, count=2):
    if type(count) is not int or not 1 <= count <= 10:
        raise ValueError("Choose 1–10 questions")
    _ta._reset()
    try:
        raw = _request(f"Return only a JSON array of exactly {count} questions. Each object must have "
                       "prompt, options (four distinct strings), topic, correct_index (integer 0–3), "
                       "explanation (grounded in material). Adapt difficulty to level.", text, level)
    finally:
        _ta._record("quiz")
    if raw.startswith("```"):
        raw = raw.split("\n", 1)[1].rsplit("```", 1)[0].strip()
    items = json.loads(raw)
    if not isinstance(items, list) or len(items) != count:
        raise ValueError("Unexpected quiz format; retry generation.")
    quiz, keys = [], {}
    for item in items:
        if not isinstance(item, dict):
            raise ValueError("Invalid question")
        opts, idx = item.get("options"), item.get("correct_index")
        if (not isinstance(opts, list) or len(opts) != 4
                or not all(isinstance(o, str) and o.strip() for o in opts)
                or len(set(o.strip().casefold() for o in opts)) != 4
                or type(idx) is not int or not 0 <= idx < 4
                or not all(isinstance(item.get(k), str) and item[k].strip()
                           for k in ("prompt", "topic", "explanation"))):
            raise ValueError("Invalid quiz output; retry generation.")
        qid = uuid.uuid4().hex
        quiz.append({"id": qid, "prompt": item["prompt"], "options": opts, "topic": item["topic"]})
        keys[qid] = (idx, item["explanation"])
    _KEYS.update(keys)
    return quiz


def evaluate_quiz(quiz, answers, level):
    if level not in ("Beginner", "Intermediate", "Advanced") or not quiz \
            or set(answers) != {q["id"] for q in quiz}:
        raise ValueError("Answer all questions")
    details = []
    for q in quiz:
        selected = answers[q["id"]]
        if type(selected) is not int or not 0 <= selected < len(q["options"]):
            raise ValueError("Invalid answer")
        if q["id"] not in _KEYS:
            raise ValueError("Generate a new quiz first")
        correct, explanation = _KEYS[q["id"]]
        details.append({"id": q["id"], "prompt": q["prompt"], "topic": q["topic"],
                        "selected_index": selected, "correct_index": correct,
                        "is_correct": selected == correct, "explanation": explanation})
    n_correct = sum(d["is_correct"] for d in details)
    score = 100 * n_correct / len(details)
    weak = sorted({d["topic"] for d in details if not d["is_correct"]})
    return {"score": score, "correct": n_correct, "total": len(details), "details": details,
            "recommendation": ("Review: " + ", ".join(weak) + ". Then retry.") if weak
            else "Great work. Try the recommended level.",
            "next_level": next_level(level, score)}
