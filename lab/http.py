"""Sınırlı, kibar HTTP istemcisi: zaman aşımı, istek bütçesi, bekleme."""
from __future__ import annotations

import json
import os
import time
import urllib.parse
import urllib.request

UA = "SAVRAN-Discovery-Lab/0.1 (+mailto:info@aisaasavran.com)"
OPENALEX = "https://api.openalex.org/"


class BudgetExceeded(Exception):
    pass


class Client:
    def __init__(self, max_requests: int, delay: float, timeout: float, sleep=time.sleep):
        self.max_requests = max_requests
        self.delay = delay
        self.timeout = timeout
        self.count = 0
        self._last = 0.0
        self._sleep = sleep

    def get(self, url: str, params: dict | None = None, headers: dict | None = None) -> bytes:
        if self.count >= self.max_requests:
            raise BudgetExceeded(f"istek sınırı doldu ({self.max_requests})")
        if not url.startswith("https://"):
            raise ValueError("yalnız https adresleri")
        wait = self.delay - (time.monotonic() - self._last)
        if self.count and wait > 0:
            self._sleep(wait)
        if params:
            url = f"{url}?{urllib.parse.urlencode(params)}"
        hdrs = {"User-Agent": UA, **(headers or {})}
        key = os.environ.get("OPENALEX_API_KEY", "").strip()
        if key and url.startswith(OPENALEX):
            # Ücretsiz OpenAlex anahtarı (günlük hak 10×). URL'e değil başlığa konur: günlüğe/commit'e sızmaz.
            hdrs["Authorization"] = f"Bearer {key}"
        req = urllib.request.Request(url, headers=hdrs)
        self.count += 1
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as r:  # noqa: S310 (https zorunlu)
                return r.read(5_000_000)
        finally:
            self._last = time.monotonic()

    def get_json(self, url: str, params: dict | None = None, headers: dict | None = None):
        return json.loads(self.get(url, params, headers))
