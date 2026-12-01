"""Kalıcı yanıt deposu: dış API'den bir kez alınan veri tekrar istenmez.

research/store/<kaynak>/<anahtar>.json.gz — anahtar = sha1(url + sıralı parametreler). API anahtarı ve başlıklar
anahtara/dosyaya GİRMEZ. Her kayıt alındığı tarihi taşır; `ttl_days` dolunca yenilenir.
Lisans: OpenAlex verisi CC0 (yeniden dağıtım serbest). Boyut politikası: docs/LIMITLER.md.
"""
from __future__ import annotations

import datetime as dt
import gzip
import hashlib
import json
from pathlib import Path

STORE = Path("research") / "store"


class Store:
    def __init__(self, root: Path, source: str, ttl_days: int = 90, today: dt.date | None = None):
        self.dir = root / STORE / source
        self.ttl = ttl_days
        self.today = today or dt.date.today()
        self.hits = self.misses = 0

    @staticmethod
    def key(url: str, params: dict | None) -> str:
        return hashlib.sha1((url + json.dumps(params or {}, sort_keys=True)).encode()).hexdigest()

    def get(self, url: str, params: dict | None):
        p = self.dir / f"{self.key(url, params)}.json.gz"
        if not p.exists():
            self.misses += 1
            return None
        try:
            rec = json.loads(gzip.decompress(p.read_bytes()))
            age = (self.today - dt.date.fromisoformat(rec["fetched"])).days
        except (OSError, ValueError, KeyError):
            self.misses += 1
            return None
        if age > self.ttl:
            self.misses += 1
            return None
        self.hits += 1
        return rec["data"]

    def put(self, url: str, params: dict | None, data) -> None:
        self.dir.mkdir(parents=True, exist_ok=True)
        rec = {"fetched": self.today.isoformat(), "url": url, "params": params or {}, "data": data}
        raw = json.dumps(rec, ensure_ascii=False, sort_keys=True).encode()
        (self.dir / f"{self.key(url, params)}.json.gz").write_bytes(gzip.compress(raw, 9, mtime=0))

    def size_bytes(self) -> int:
        return sum(f.stat().st_size for f in self.dir.glob("*.json.gz")) if self.dir.exists() else 0
