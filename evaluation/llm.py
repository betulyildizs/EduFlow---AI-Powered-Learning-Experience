"""
Shared LLM call used by the judge.

- reads .env / env.txt
- free-tier rate limiting per model (default: at most one request every 13 s)
- retries on HTTP 429 / 503, stops immediately when the daily quota is exhausted
"""
import json
import os
import time

_HERE = os.path.dirname(os.path.abspath(__file__))
for _name in ("env.txt", ".env"):
    _path = os.path.join(_HERE, _name)
    if not os.path.exists(_path):
        continue
    for _line in open(_path, encoding="utf-8"):
        if "=" in _line and not _line.strip().startswith("#"):
            _k, _v = _line.strip().split("=", 1)
            if _v:
                os.environ.setdefault(_k.strip(), _v.strip())

MIN_INTERVAL = float(os.getenv("JUDGE_MIN_INTERVAL", "13"))
_last_call = {}  # model -> time of last request
LAST_API_SECONDS = [None]  # duration of the last successful request (no throttling / retry waits)


def call_json(prompt: str, model: str, temperature: float = 0) -> tuple[dict, int]:
    """Sends the prompt and returns (parsed JSON answer, total tokens)."""
    from openai import (OpenAI, RateLimitError, InternalServerError,
                        APIConnectionError, APITimeoutError)
    client = OpenAI(api_key=os.environ["OPENAI_API_KEY"],
                    base_url=os.getenv("OPENAI_BASE_URL") or None)
    for attempt in range(6):
        wait = MIN_INTERVAL - (time.time() - _last_call.get(model, 0))
        if wait > 0:
            time.sleep(wait)
        _last_call[model] = time.time()
        try:
            t_api = time.perf_counter()
            resp = client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                temperature=temperature,
                response_format={"type": "json_object"},
            )
            LAST_API_SECONDS[0] = time.perf_counter() - t_api
            text = resp.choices[0].message.content.strip()
            text = text.removeprefix("```json").removeprefix("```").removesuffix("```")
            tokens = resp.usage.total_tokens if resp.usage else 0
            return json.loads(text), tokens
        except (RateLimitError, InternalServerError, APIConnectionError, APITimeoutError) as e:
            code = getattr(e, "status_code", "connection error")
            if "per day" in str(getattr(e, "body", "")):
                raise RuntimeError(
                    f"Daily quota exhausted for {model}. Try again tomorrow or set another "
                    "model in .env.") from None
            pause = 20 * (attempt + 1)
            print(f"   HTTP {code} ({model}) – retrying in {pause} s ({attempt + 1}/6)")
            time.sleep(pause)
    raise RuntimeError(f"{model} did not answer after 6 attempts (model busy?). "
                       "Set another model in .env.")


def as_list(out, key: str) -> list:
    """Accepts both {"key": [...]} and a bare [...] answer from the model."""
    if isinstance(out, list):
        return out
    if key in out:
        return out[key]
    for v in out.values():          # key spelled differently: take the first list
        if isinstance(v, list):
            return v
    return [out]                     # a single object was returned
