"""
Runs the team's REAL backend (backend/engine.py) outside Streamlit, for evaluation only.
No team file is modified; everything below is done at runtime inside the evaluation process.

1. Answer-key store: backend.session._store() needs Streamlit session_state. As in the team's own
   tests (tests/test_engine.py) it is replaced by a plain dict.
2. Configuration: the backend reads LLM_API_KEY / LLM_BASE_URL / LLM_MODEL. They are filled from
   the evaluation .env (OPENAI_API_KEY / OPENAI_BASE_URL / TEAM_MODEL or TUTOR_MODEL) unless
   already set.
3. Token usage: backend.llm_service.urlopen is wrapped to read the `usage` field of each
   response, so tokens per summary / quiz can be reported (the backend does not expose it).
4. Retries: HTTP 429 / 503 / timeouts are retried (the backend itself does not retry).
   Every retry is counted in RETRIES so it can be reported.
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

USAGE = {"summary": None, "quiz": None, "evaluate": 0}
API_SECONDS = {"summary": None, "quiz": None}  # successful request only (no retry waits)
RETRIES = {"count": 0}
_last_tokens = [None]
_last_api_s = [None]
_orig_urlopen = _llm.urlopen


def _urlopen_with_usage(req, timeout=90):
    for attempt in range(6):
        try:
            t_api = time.perf_counter()
            resp = _orig_urlopen(req, timeout=timeout)
            data = resp.read()
            resp.close()
            _last_api_s[0] = time.perf_counter() - t_api
            try:
                _last_tokens[0] = (json.loads(data).get("usage") or {}).get("total_tokens")
            except ValueError:
                _last_tokens[0] = None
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
    _last_tokens[0] = None
    s = _gen.generate_summary(text, level)
    USAGE["summary"] = _last_tokens[0]
    API_SECONDS["summary"] = _last_api_s[0]
    return s


def generate_quiz(text, level, count=2):
    _last_tokens[0] = None
    q = _gen.generate_quiz(text, level, count)
    USAGE["quiz"] = _last_tokens[0]
    API_SECONDS["quiz"] = _last_api_s[0]
    return q


def evaluate_quiz(quiz, answers, level):
    return _fb.evaluate_quiz(quiz, answers, level)
