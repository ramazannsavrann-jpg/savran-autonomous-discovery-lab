"""arXiv API (Atom). Ücretsiz; kullanım kuralı: istekler arası ≥3 sn."""
from __future__ import annotations

import re
import xml.etree.ElementTree as ET

from lab.records import Record

NS = {"a": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}


def search(client, cfg: dict, query: str, limit: int) -> list[Record]:
    raw = client.get(cfg["url"], {"search_query": query, "start": 0, "max_results": limit,
                                  "sortBy": "submittedDate", "sortOrder": "descending"})
    return parse(raw, cfg.get("reliability", "preprint"), query)


def parse(raw: bytes, reliability: str, query: str = "") -> list[Record]:
    root = ET.fromstring(raw)
    out = []
    for e in root.findall("a:entry", NS):
        idurl = (e.findtext("a:id", "", NS) or "").strip()
        m = re.search(r"arxiv\.org/abs/(.+)$", idurl)
        if not m:
            continue  # hata girdisi vb.
        doi = e.findtext("arxiv:doi", None, NS)
        out.append(Record(
            source="arxiv", reliability=reliability,
            title=" ".join((e.findtext("a:title", "", NS) or "").split()),
            url=idurl.replace("http://", "https://"),
            published=(e.findtext("a:published", "", NS) or "")[:10] or None,
            authors=[a.findtext("a:name", "", NS) for a in e.findall("a:author", NS)][:10],
            summary=" ".join((e.findtext("a:summary", "", NS) or "").split())[:1200],
            doi=doi.strip() if doi else None,
            arxiv_id=m.group(1), query=query))
    return out
