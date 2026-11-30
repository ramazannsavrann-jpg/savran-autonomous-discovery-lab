"""Anahtar kelime puanlamasıyla kayıtları projelere atar (açıklanabilir, ücretsiz)."""
from __future__ import annotations

import re

from lab.records import Record


def score(text: str, keywords: list[str]) -> int:
    t = " " + re.sub(r"[^a-z0-9\-]+", " ", text.lower()) + " "
    return sum(1 for k in keywords if f" {k} " in t or (" " in k and k in t))


def classify(rec: Record, projects: dict, origin: str, cross_min: int = 2) -> dict:
    """Sorguyu soran proje her zaman puan+1 ile eklenir; diğer projeler en az
    `cross_min` anahtar kelime eşleşirse eklenir (çapraz fırsat)."""
    text = f"{rec.title} {rec.title} {rec.summary}"  # başlık iki kat ağırlıklı
    out = {}
    for pid, p in projects.items():
        s = score(text, p.keywords)
        if pid == origin:
            out[pid] = s + 1
        elif s >= cross_min:
            out[pid] = s
    return dict(sorted(out.items(), key=lambda kv: -kv[1]))
