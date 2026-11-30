"""Günlük literatür taraması: arXiv Atom API (ücretsiz, anahtarsız).

Ağ erişimi tek bir noktada (`http_fetch`) yapılır; testler bu fonksiyonu
sahte bir fetcher ile değiştirir, böylece testler ağsız çalışır.
"""

from __future__ import annotations

import json
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
from typing import Any, Callable

from lab import __version__, journal
from lab.config import LabConfig

ARXIV_API = "https://export.arxiv.org/api/query"
ATOM = "{http://www.w3.org/2005/Atom}"
USER_AGENT = f"savran-discovery-lab/{__version__}"

Fetcher = Callable[[str], bytes]


def build_url(query: str, max_results: int) -> str:
    qs = urllib.parse.urlencode({
        "search_query": query,
        "start": 0,
        "max_results": max_results,
        "sortBy": "submittedDate",
        "sortOrder": "descending",
    })
    return f"{ARXIV_API}?{qs}"


def http_fetch(url: str, timeout: float = 30.0) -> bytes:
    if not url.startswith(ARXIV_API):
        raise ValueError(f"Yalnızca arXiv API adresine istek atılır: {url}")
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310 — sabit https adresi
        return resp.read()


def parse_atom(xml_bytes: bytes) -> list[dict[str, Any]]:
    root = ET.fromstring(xml_bytes)
    papers = []
    for entry in root.findall(f"{ATOM}entry"):
        def text(tag: str) -> str:
            el = entry.find(f"{ATOM}{tag}")
            return " ".join((el.text or "").split()) if el is not None else ""

        arxiv_id = text("id").rsplit("/abs/", 1)[-1]
        if not arxiv_id:
            continue
        papers.append({
            "id": arxiv_id,
            "title": text("title"),
            "summary": text("summary"),
            "published": text("published"),
            "authors": [" ".join((a.findtext(f"{ATOM}name") or "").split())
                        for a in entry.findall(f"{ATOM}author")],
            "url": f"https://arxiv.org/abs/{arxiv_id}",
        })
    return papers


def score(paper: dict[str, Any], keywords: tuple[str, ...]) -> int:
    """Sezgisel alaka puanı: anahtar kelime eşleşme sayısı (başlık x2)."""
    title = paper.get("title", "").lower()
    summary = paper.get("summary", "").lower()
    return sum(2 * (k in title) + (k in summary) for k in keywords)


def _load_seen(data_dir: Path) -> set[str]:
    p = data_dir / "research" / "seen.json"
    if p.is_file():
        try:
            return set(json.loads(p.read_text(encoding="utf-8")))
        except (json.JSONDecodeError, TypeError):
            return set()
    return set()


def _save_seen(data_dir: Path, seen: set[str]) -> None:
    p = data_dir / "research" / "seen.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(sorted(seen), indent=0) + "\n", encoding="utf-8")


def run_daily(cfg: LabConfig, data_dir: Path, fetch: Fetcher = http_fetch,
              now: datetime | None = None, sleep: Callable[[float], None] = time.sleep,
              dry_run: bool = False) -> dict[str, Any]:
    now = now or journal.utcnow()
    seen = _load_seen(data_dir)
    new_papers: list[dict[str, Any]] = []
    failures: list[dict[str, str]] = []

    for i, q in enumerate(cfg.queries):
        url = build_url(q.query, cfg.max_results_per_query)
        if dry_run:
            failures.append({"query": q.id, "error": f"dry-run, istek atılmadı: {url}"})
            continue
        if i > 0:
            sleep(cfg.request_delay_seconds)
        try:
            papers = parse_atom(fetch(url))
        except Exception as exc:  # noqa: BLE001 — her sorgu bağımsız
            failures.append({"query": q.id, "error": f"{type(exc).__name__}: {exc}"})
            continue
        for p in papers:
            if p["id"] in seen:
                continue
            seen.add(p["id"])
            p["query_id"] = q.id
            p["score"] = score(p, cfg.keywords)
            new_papers.append(p)

    new_papers.sort(key=lambda p: (-p["score"], p["id"]))
    day = now.strftime("%Y-%m-%d")
    out = {
        "date": day,
        "generated_utc": now.isoformat(timespec="seconds"),
        "source": "arXiv API",
        "evidence_note": ("Makale özetleri literatür girdisidir; laboratuvarca doğrulanmış "
                          "sonuç DEĞİLDİR (sınıf E: henüz test edilmemiş fikir)."),
        "queries": [q.id for q in cfg.queries],
        "new_count": len(new_papers),
        "failures": failures,
        "papers": new_papers,
    }
    if dry_run:
        return out

    rdir = data_dir / "research"
    rdir.mkdir(parents=True, exist_ok=True)
    (rdir / f"{day}.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (rdir / f"{day}.md").write_text(render_digest(out), encoding="utf-8")
    _save_seen(data_dir, seen)

    ok = len(failures) < len(cfg.queries)
    journal.append(data_dir, "research", day, "ok" if ok else "failed",
                   {"new_papers": len(new_papers), "failed_queries": [f["query"] for f in failures]},
                   when=now)
    return out


def render_digest(out: dict[str, Any], top: int = 15) -> str:
    lines = [f"# Günlük araştırma özeti — {out['date']}", "",
             f"Kaynak: {out['source']} · yeni makale: **{out['new_count']}**", "",
             f"> {out['evidence_note']}", ""]
    if out["failures"]:
        lines += ["## Başarısız sorgular", ""]
        lines += [f"- `{f['query']}`: {f['error']}" for f in out["failures"]]
        lines.append("")
    lines += ["## En alakalı makaleler (sezgisel puan)", ""]
    if not out["papers"]:
        lines.append("_Yeni makale yok._")
    for p in out["papers"][:top]:
        authors = ", ".join(p["authors"][:3]) + (" vd." if len(p["authors"]) > 3 else "")
        lines.append(f"- **[{p['title']}]({p['url']})** — {authors} "
                     f"(`{p['query_id']}`, puan {p['score']})")
    return "\n".join(lines) + "\n"
