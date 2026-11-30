"""Resmî teknik duyuru/dokümantasyon akışları (RSS 2.0 ve Atom). Ücretsiz.
Sorgu = akış adresi. Proje anahtar kelimesi eşleşmeyen girdiler research.scan'de elenir
(`require_keyword_match`)."""
from __future__ import annotations

import email.utils
import re
import xml.etree.ElementTree as ET

from lab.records import Record

ATOM = "{http://www.w3.org/2005/Atom}"


def search(client, cfg: dict, query: str, limit: int) -> list[Record]:
    return parse(client.get(query), cfg.get("reliability", "official-doc"), query)[:limit]


def _date(s: str | None) -> str | None:
    if not s:
        return None
    s = s.strip()
    if re.match(r"^\d{4}-\d{2}-\d{2}", s):
        return s[:10]
    try:
        return email.utils.parsedate_to_datetime(s).date().isoformat()
    except (TypeError, ValueError):
        return None


def _text(s: str | None) -> str:
    return " ".join(re.sub(r"<[^>]+>", " ", s or "").split())


def parse(raw: bytes, reliability: str, query: str = "") -> list[Record]:
    root = ET.fromstring(raw)
    host = re.sub(r"^https?://([^/]+).*$", r"\1", query)
    out = []
    for it in root.iter("item"):  # RSS 2.0
        title, link = _text(it.findtext("title")), (it.findtext("link") or "").strip()
        if title and link.startswith("https://"):
            out.append(Record(source="feed", reliability=reliability, title=title, url=link,
                              published=_date(it.findtext("pubDate")), authors=[host],
                              summary=_text(it.findtext("description"))[:1200], query=query,
                              meta={"feed": query}))
    for it in root.iter(f"{ATOM}entry"):  # Atom
        title = _text(it.findtext(f"{ATOM}title"))
        link_el = it.find(f"{ATOM}link[@rel='alternate']")
        if link_el is None:  # Element boşken False sayılır; `or` kullanılmaz
            link_el = it.find(f"{ATOM}link")
        link = (link_el.get("href") if link_el is not None else "") or ""
        if title and link.startswith("https://"):
            out.append(Record(source="feed", reliability=reliability, title=title, url=link,
                              published=_date(it.findtext(f"{ATOM}updated") or it.findtext(f"{ATOM}published")),
                              authors=[host], summary=_text(it.findtext(f"{ATOM}summary")
                                                            or it.findtext(f"{ATOM}content"))[:1200],
                              query=query, meta={"feed": query}))
    return out
