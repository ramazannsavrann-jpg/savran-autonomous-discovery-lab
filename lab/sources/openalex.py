"""OpenAlex (https://openalex.org). Ücretsiz, anahtarsız; `mailto` ile "polite pool".
Son 2 yılın en çok atıf alan çalışmaları: hakemli/indeksli yayın + atıf sayısı (fırsat puanı için)."""
from __future__ import annotations

import datetime as dt

from lab.records import Record


def search(client, cfg: dict, query: str, limit: int) -> list[Record]:
    since = (dt.date.today() - dt.timedelta(days=cfg.get("since_days", 730))).isoformat()
    data = client.get_json(cfg["url"], {
        "search": query, "per-page": min(limit, 50), "sort": "cited_by_count:desc",
        "filter": f"from_publication_date:{since},to_publication_date:{dt.date.today().isoformat()}",
        "mailto": cfg.get("mailto", "")})
    return parse(data, cfg.get("reliability", "indexed-publication"), query)


def abstract(inv: dict | None) -> str:
    """OpenAlex özeti ters dizin olarak verir: {kelime: [konumlar]} → metin."""
    if not inv:
        return ""
    pos = sorted((i, w) for w, idx in inv.items() for i in idx)
    return " ".join(w for _, w in pos)


def parse(data: dict, reliability: str, query: str = "") -> list[Record]:
    out = []
    for it in data.get("results", []):
        title = " ".join((it.get("title") or "").split())
        if not title:
            continue
        doi = (it.get("doi") or "").replace("https://doi.org/", "") or None
        loc = (it.get("primary_location") or {})
        venue = ((loc.get("source") or {}).get("display_name")) or ""
        oa = it.get("open_access") or {}
        out.append(Record(
            source="openalex", reliability=reliability, title=title,
            url=it.get("doi") or it.get("id", ""), published=it.get("publication_date"),
            authors=[a["author"]["display_name"] for a in it.get("authorships", [])[:10]],
            summary=abstract(it.get("abstract_inverted_index"))[:1200], doi=doi, query=query,
            meta={"cited_by_count": it.get("cited_by_count", 0), "type": it.get("type"),
                  "venue": venue, "oa_url": oa.get("oa_url"), "openalex_id": it.get("id")}))
    return out
