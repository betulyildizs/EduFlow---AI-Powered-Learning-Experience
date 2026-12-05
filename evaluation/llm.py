"""
Ortak LLM çağrı fonksiyonu (judge ve baseline_tutor ikisi de bunu kullanır).

- .env / env.txt dosyasını okur
- Free tier için her model ayrı ayrı yavaşlatılır (dakikada 5 istek -> 13 sn arayla)
- 429 / 503 hatalarında bekleyip tekrar dener, günlük kota dolarsa hemen durur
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
    """LLM'e prompt gönderir, JSON cevabı ve kullanılan token sayısını döndürür."""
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
            code = getattr(e, "status_code", "baglanti")
            if "per day" in str(getattr(e, "body", "")):
                raise RuntimeError(
                    f"GÜNLÜK KOTA DOLDU ({model}). Yarın tekrar dene ya da .env içinde "
                    "bu modeli başka bir modelle değiştir.") from None
            pause = 20 * (attempt + 1)
            print(f"   Hata {code} ({model}) – {pause} sn bekleyip tekrar deniyorum "
                  f"({attempt + 1}/6)...")
            time.sleep(pause)
    raise RuntimeError(f"{model} 6 denemede de cevap vermedi. Model yoğun olabilir: "
                       ".env içinde başka bir modelle değiştir.")


def as_list(out, key: str) -> list:
    """Model bazen {"key": [...]} yerine direkt [...] döndürür: ikisini de kabul et."""
    if isinstance(out, list):
        return out
    if key in out:
        return out[key]
    for v in out.values():          # anahtar farklı yazılmışsa ilk listeyi al
        if isinstance(v, list):
            return v
    return [out]                     # tek bir nesne döndüyse
