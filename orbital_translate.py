"""Drop-in replacement for deep_translator.GoogleTranslator used by the ORBITAL tools.

deep-translator scrapes translate.google.com/m, which now answers every request
with HTTP 429, so all overseas articles were left untranslated. This class calls
the translate.googleapis.com "gtx" endpoint instead and falls back to
deep-translator when that fails. Same interface: GoogleTranslator(source, target)
and .translate(text) / .translate_batch(texts).
"""
from __future__ import annotations

import json
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

_URL = "https://translate.googleapis.com/translate_a/single"
_MIN_INTERVAL = 0.25  # seconds between requests across all threads
_TRIP_AFTER = 4       # consecutive 429s before giving up for the rest of the run
_lock = threading.Lock()
_last = [0.0]
_state = {"busy_in_a_row": 0, "tripped": False}


class RateLimited(Exception):
    pass

try:  # optional fallback
    from deep_translator import GoogleTranslator as _DeepTranslator  # type: ignore
except Exception:  # pragma: no cover
    _DeepTranslator = None


def _throttle() -> None:
    with _lock:
        wait = _last[0] + _MIN_INTERVAL - time.monotonic()
        if wait > 0:
            time.sleep(wait)
        _last[0] = time.monotonic()


def _gtx(text: str, source: str, target: str, timeout: float = 15.0) -> str:
    query = urllib.parse.urlencode({"client": "gtx", "sl": source, "tl": target, "dt": "t"})
    body = urllib.parse.urlencode({"q": text}).encode("utf-8")
    req = urllib.request.Request(
        f"{_URL}?{query}",
        data=body,
        headers={
            "Content-Type": "application/x-www-form-urlencoded;charset=UTF-8",
            "User-Agent": "Mozilla/5.0",
        },
    )
    for attempt in range(3):
        if _state["tripped"]:
            raise RateLimited()
        _throttle()
        try:
            with urllib.request.urlopen(req, timeout=timeout) as res:
                data = json.loads(res.read().decode("utf-8"))
            _state["busy_in_a_row"] = 0
            return "".join(seg[0] for seg in (data[0] or []) if seg and seg[0])
        except urllib.error.HTTPError as e:
            if e.code != 429:
                raise
            with _lock:
                _state["busy_in_a_row"] += 1
                if _state["busy_in_a_row"] >= _TRIP_AFTER and not _state["tripped"]:
                    _state["tripped"] = True
                    print("  ORBITAL: 翻訳サーバーの回数制限に達したため、残りは次回に翻訳します", flush=True)
            if attempt < 2:
                time.sleep(3 * (attempt + 1))
    raise RateLimited()


class GoogleTranslator:
    def __init__(self, source: str = "auto", target: str = "ja", **_: object) -> None:
        self.source = source
        self.target = target

    def translate(self, text: str, **_: object) -> str:
        text = text or ""
        if not text.strip():
            return text
        try:
            out = _gtx(text[:4800], self.source, self.target)
            if out:
                return out
        except RateLimited:
            raise  # callers already treat exceptions as "not translated"
        except Exception:
            pass
        if _DeepTranslator is not None:
            return _DeepTranslator(source=self.source, target=self.target).translate(text)
        return ""

    def translate_batch(self, batch: list[str], **kw: object) -> list[str]:
        return [self.translate(t, **kw) for t in batch]
