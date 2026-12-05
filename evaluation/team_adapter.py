"""
Runs the team's REAL backend (backend/engine.py) outside Streamlit, for evaluation only.
No team file is modified; everything below is done at runtime inside the evaluation process.

1. Answer-key store: backend.session._store() needs Streamlit session_state. As in the team's own
   tests (tests/test_engine.py) it is replaced by a plain dict.
2. Configuration: the backend reads LLM_API_KEY / LLM_BASE_URL / LLM_MODEL. They are filled from
   the evaluation .env (OPENAI_API_KEY / OPENAI_BASE_URL / TEAM_MODEL) unless
   already set.
3. Token usage and model time: backend.llm_service.urlopen is wrapped to read the `usage` field
   and time each successful request. Values are summed over ALL LLM calls of one service call,
   because generate_quiz may regenerate internally (LLM_CALLS > 1).
4. Retries: HTTP 429 / 500 / 503 and timeouts are retried here, before the backend's own retry
   logic in llm_service._send is reached, so that every retry can be counted in RETRIES.
"""
import io
import json
import os
import sys
import time
from urllib.error import HTTPError, URLError

import llm  # noqa: F401  (loads the evaluation .env)

REPO = os.path.abspath(os.getenv("EDUFLOW_PATH", os.path.join(os.path.dirname(__file__), "..")))
sys.path.insert(0, REPO)

os.environ.setdefault("EDUFLOW_MODE", "real")
os.environ.setdefault("LLM_API_KEY", os.environ.get("OPENAI_API_KEY", ""))
os.environ.setdefault("LLM_BASE_URL", os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1"))
os.environ.setdefault("LLM_MODEL", os.environ.get("TEAM_MODEL") or os.environ.get("TUTOR_MODEL", ""))

import backend.feedback as _fb          # noqa: E402
import backend.generation as _gen       # noqa: E402
import backend.llm_service as _llm      # noqa: E402
from backend.engine import extract_text  # noqa: E402,F401

MODEL = os.environ["LLM_MODEL"]
_KEYS: dict = {}
_gen._store = lambda: _KEYS
_fb._store = lambda: _KEYS

USAGE = {"summary": None, "quiz": None, "evaluate": 0}       # total tokens of all LLM calls
API_SECONDS = {"summary": None, "quiz": None}  # model time of all successful calls (no waits)
LLM_CALLS = {"summary": None, "quiz": None}    # >1 = the backend regenerated internally
_acc = {"tokens": 0, "api_s": 0.0, "calls": 0, "tokens_known": True}
RETRIES = {"count": 0}
def _reset():
    _acc.update(tokens=0, api_s=0.0, calls=0, tokens_known=True)


def _record(kind):
    USAGE[kind] = _acc["tokens"] if _acc["tokens_known"] else None
    API_SECONDS[kind] = _acc["api_s"]
    LLM_CALLS[kind] = _acc["calls"]
_orig_urlopen = _llm.urlopen


def _urlopen_with_usage(req, timeout=90):
    for attempt in range(6):
        try:
            t_api = time.perf_counter()
            resp = _orig_urlopen(req, timeout=timeout)
            data = resp.read()
            resp.close()
            _acc["api_s"] += time.perf_counter() - t_api
            _acc["calls"] += 1
            try:
                tok = (json.loads(data).get("usage") or {}).get("total_tokens")
            except ValueError:
                tok = None
            if isinstance(tok, int):
                _acc["tokens"] += tok
            else:
                _acc["tokens_known"] = False
            return io.BytesIO(data)
        except HTTPError as e:
            if e.code not in (429, 500, 503) or attempt == 5:
                raise
            reason = f"HTTP {e.code}"
        except (URLError, TimeoutError) as e:
            if attempt == 5:
                raise
            reason = type(e).__name__
        RETRIES["count"] += 1
        pause = 20 * (attempt + 1)
        print(f"   team backend: {reason} – retrying in {pause} s ({attempt + 1}/5)")
        time.sleep(pause)


_llm.urlopen = _urlopen_with_usage


def generate_summary(text, level):
    _reset()
    try:
        return _gen.generate_summary(text, level)
    finally:
        _record("summary")


def generate_quiz(text, level, count=2):
    _reset()
    try:
        return _gen.generate_quiz(text, level, count)
    finally:
        _record("quiz")


def evaluate_quiz(quiz, answers, level):
    return _fb.evaluate_quiz(quiz, answers, level)
