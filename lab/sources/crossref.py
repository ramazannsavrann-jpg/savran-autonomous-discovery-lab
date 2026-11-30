"""Crossref REST API. Ücretsiz; mailto ile "polite pool"."""
from __future__ import annotations

import re

from lab.records import Record


def search(client, cfg: dict, query: str, limit: int) -> list[Record]:
    data = client.get_json(cfg["url"], {
        "query": query, "rows": limit, "sort": "published", "order": "desc",
        "select": "DOI,title,author,published,abstract,URL,type",
        "mailto": cfg.get("mailto", "")})
    return parse(data, cfg.get("reliability", "indexed-publication"), query)


def _date(item: dict) -> str | None:
    parts = (item.get("published") or {}).get("date-parts") or [[]]
    p = parts[0]
    if not p or p[0] is None:
        return None
    return "-".join([f"{p[0]:04d}"] + [f"{x:02d}" for x in p[1:3]])


def parse(data: dict, reliability: str, query: str = "") -> list[Record]:
    out = []
    for it in (data.get("message") or {}).get("items", []):
        title = " ".join((it.get("title") or [""])[0].split())
        if not title:
            continue
        authors = [" ".join(filter(None, [a.get("given"), a.get("family")])) for a in it.get("author", [])][:10]
        abstract = re.sub(r"<[^>]+>", " ", it.get("abstract") or "")
        out.append(Record(
            source="crossref", reliability=reliability, title=title,
            url=it.get("URL") or f"https://doi.org/{it['DOI']}", published=_date(it),
            authors=authors, summary=" ".join(abstract.split())[:1200],
            doi=it.get("DOI"), query=query))
    return out
