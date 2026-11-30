"""Zenodo (CERN) açık veri/yazılım arşivi. Ücretsiz, anahtarsız. Veri setleri ve yazılım kayıtları.
Bulunan dosyalar İNDİRİLMEZ ve ÇALIŞTIRILMAZ; yalnız kayıt tutulur."""
from __future__ import annotations

import re

from lab.records import Record


def search(client, cfg: dict, query: str, limit: int) -> list[Record]:
    params = {"q": query, "size": min(limit, 25), "sort": "mostrecent"}
    if cfg.get("type"):
        params["type"] = cfg["type"]
    return parse(client.get_json(cfg["url"], params), cfg.get("reliability", "open-dataset"), query)


def parse(data: dict, reliability: str, query: str = "") -> list[Record]:
    out = []
    for it in (data.get("hits") or {}).get("hits", []):
        md = it.get("metadata") or {}
        title = " ".join((md.get("title") or "").split())
        if not title:
            continue
        desc = re.sub(r"<[^>]+>", " ", md.get("description") or "")
        stats = it.get("stats") or {}
        out.append(Record(
            source="zenodo", reliability=reliability, title=title,
            url=(it.get("links") or {}).get("self_html") or f"https://zenodo.org/records/{it.get('id')}",
            published=md.get("publication_date"), authors=[c.get("name", "") for c in md.get("creators", [])[:10]],
            summary=" ".join(desc.split())[:1200], doi=it.get("doi"), query=query,
            meta={"resource_type": (md.get("resource_type") or {}).get("type"),
                  "downloads": stats.get("downloads"), "license": (md.get("license") or {}).get("id")}))
    return out
