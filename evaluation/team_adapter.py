"""Evaluation adapter for the integrated EduFlow backend."""

import os
import sys
import time
from urllib.error import HTTPError

import llm

REPO = os.path.abspath(
    os.getenv("EDUFLOW_PATH", os.path.join(os.path.dirname(__file__), ".."))
)
sys.path.insert(0, REPO)

os.environ.setdefault("EDUFLOW_MODE", "real")
os.environ.setdefault("LLM_API_KEY", os.getenv("OPENAI_API_KEY", ""))
os.environ.setdefault("LLM_BASE_URL", os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1"))
os.environ.setdefault("LLM_MODEL", os.getenv("TEAM_MODEL") or os.getenv("TUTOR_MODEL", ""))
os.environ.setdefault("LLM_MIN_INTERVAL", os.getenv("JUDGE_MIN_INTERVAL", "13"))

from backend import engine
from backend import llm_service
from backend.session import evaluation_session

MODEL = os.environ["LLM_MODEL"]
extract_text = engine.extract_text

USAGE = {"summary": None, "quiz": None, "evaluate": 0}
API_SECONDS = {"summary": None, "quiz": None}
RETRIES = {"count": 0}

_orig_urlopen = llm_service.urlopen
_api_elapsed = 0.0
_session = evaluation_session()
_session.__enter__()


def _timed_urlopen(req, timeout=90):
    global _api_elapsed
    import io

    started = time.perf_counter()
    try:
        with _orig_urlopen(req, timeout=timeout) as response:
            data = response.read()
    except HTTPError as exc:
        if exc.code in (429, 503):
            RETRIES["count"] += 1
        raise

    _api_elapsed += time.perf_counter() - started
    return io.BytesIO(data)


llm_service.urlopen = _timed_urlopen


def _measure(kind, fn, *args):
    global _api_elapsed
    _api_elapsed = 0.0

    try:
        return fn(*args)
    finally:
        USAGE[kind] = engine.USAGE.get(kind)
        API_SECONDS[kind] = _api_elapsed


def generate_summary(text, level):
    return _measure("summary", engine.generate_summary, text, level)


def generate_quiz(text, level, count=2):
    return _measure("quiz", engine.generate_quiz, text, level, count)


def evaluate_quiz(quiz, answers, level):
    return engine.evaluate_quiz(quiz, answers, level)
