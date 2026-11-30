"""Haftalık rapor: ISO haftasına ait günlük ve araştırma dosyalarını derler."""

from __future__ import annotations

import json
import re
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from lab import journal

WEEK_RE = re.compile(r"^(\d{4})-W(\d{2})$")

EVIDENCE_LEGEND = [
    "A — bilimsel olarak kanıtlanmış",
    "B — gerçek deneyle doğrulanmış (bu laboratuvarda ölçüldü)",
    "C — simülasyonla desteklenmiş",
    "D — teorik olarak mümkün görünen hipotez",
    "E — henüz test edilmemiş araştırma fikri (ör. arXiv özetleri)",
    "F — mevcut bilgilerle mümkün görünmeyen yaklaşım",
]


def parse_week(week: str) -> tuple[date, date]:
    m = WEEK_RE.match(week)
    if not m:
        raise ValueError(f"Hafta biçimi YYYY-Www olmalı (ör. 2026-W48): {week!r}")
    start = date.fromisocalendar(int(m.group(1)), int(m.group(2)), 1)
    return start, start + timedelta(days=6)


def week_label(d: date) -> str:
    y, w, _ = d.isocalendar()
    return f"{y}-W{w:02d}"


def current_week(now: datetime | None = None, previous: bool = False) -> str:
    d = (now or journal.utcnow()).date()
    if previous:
        d -= timedelta(days=7)
    return week_label(d)


def _in_range(ts: str, start: date, end: date) -> bool:
    try:
        d = datetime.fromisoformat(ts).astimezone(timezone.utc).date()
    except ValueError:
        return False
    return start <= d <= end


def collect(data_dir: Path, week: str) -> dict[str, Any]:
    start, end = parse_week(week)
    entries = [e for e in journal.read(data_dir) if _in_range(e.get("ts", ""), start, end)]
    papers: list[dict[str, Any]] = []
    research_days = []
    rdir = data_dir / "research"
    d = start
    while d <= end:
        f = rdir / f"{d.isoformat()}.json"
        if f.is_file():
            try:
                day = json.loads(f.read_text(encoding="utf-8"))
                research_days.append(d.isoformat())
                papers.extend(day.get("papers", []))
            except json.JSONDecodeError:
                entries.append({"ts": d.isoformat(), "kind": "research", "id": f.name,
                                "status": "failed", "detail": {"error": "bozuk JSON"}})
        d += timedelta(days=1)
    papers.sort(key=lambda p: (-p.get("score", 0), p.get("id", "")))
    return {"week": week, "start": start.isoformat(), "end": end.isoformat(),
            "entries": entries, "papers": papers, "research_days": research_days}


def render(c: dict[str, Any], top_papers: int = 10) -> str:
    entries = c["entries"]
    exps = [e for e in entries if e.get("kind") == "experiment"]
    research = [e for e in entries if e.get("kind") == "research"]
    failures = [e for e in entries if e.get("status") != "ok"]
    status_counts = Counter(e.get("status") for e in entries)

    L = [f"# Haftalık laboratuvar raporu — {c['week']}", "",
         f"Dönem: {c['start']} – {c['end']} (UTC)", "",
         "## Özet", "",
         f"- Araştırma taraması yapılan gün: **{len(c['research_days'])}/7**",
         f"- Bulunan yeni makale: **{len(c['papers'])}**",
         f"- Deney çalıştırması: **{len(exps)}** "
         f"(başarılı {sum(e['status'] == 'ok' for e in exps)}, "
         f"başarısız/zaman aşımı/red {sum(e['status'] != 'ok' for e in exps)})",
         f"- Günlük kayıt durumu: {dict(sorted(status_counts.items())) or '{}'}", ""]

    L += ["## Deney sonuçları (sınıf B: bu laboratuvarda gerçek ölçüm)", ""]
    ok_exps = [e for e in exps if e["status"] == "ok"]
    if not ok_exps:
        L.append("_Bu hafta başarılı deney yok._")
    else:
        latest: dict[str, dict[str, Any]] = {}
        runs = Counter(e["id"] for e in ok_exps)
        for e in sorted(ok_exps, key=lambda e: e["ts"]):
            latest[e["id"]] = e
        L += ["| Deney | Çalıştırma | Son çalıştırma | Özet |", "|---|---|---|---|"]
        for exp_id, e in sorted(latest.items()):
            head = str(e.get("detail", {}).get("headline", "")).replace("|", "\\|")
            L.append(f"| `{exp_id}` | {runs[exp_id]} | {e['ts']} | {head} |")
    L.append("")

    L += ["## Başarısızlıklar ve öğrenilenler", ""]
    if not failures:
        L.append("_Bu hafta kayıtlı başarısızlık yok._")
    else:
        for e in failures:
            err = e.get("detail", {}).get("error") or e.get("detail", {}).get("failed_queries")
            L.append(f"- {e.get('ts')} · {e.get('kind')} `{e.get('id')}` → **{e.get('status')}**: {err}")
        L += ["", "Bu kayıtlar silinmez; aynı hatanın tekrarını önlemek için bir sonraki "
                  "haftanın planına girdi olarak kullanılır."]
    L.append("")

    L += [f"## Literatür: en alakalı {top_papers} makale (sınıf E)", "",
          "> Sezgisel anahtar kelime puanına göre sıralanmıştır; laboratuvarca doğrulanmamıştır.", ""]
    if not c["papers"]:
        L.append("_Bu hafta kayıtlı makale yok._")
    for p in c["papers"][:top_papers]:
        L.append(f"- [{p.get('title', '?')}]({p.get('url', '')}) — `{p.get('query_id', '?')}`, "
                 f"puan {p.get('score', 0)}")
    L.append("")

    L += ["## Kanıt sınıfları", ""] + [f"- {x}" for x in EVIDENCE_LEGEND] + [""]
    return "\n".join(L)


def write_weekly(data_dir: Path, week: str) -> Path:
    c = collect(data_dir, week)
    out = data_dir / "reports" / "weekly" / f"{week}.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render(c), encoding="utf-8")
    journal.append(data_dir, "report", week, "ok",
                   {"file": str(out.relative_to(data_dir)), "entries": len(c["entries"]),
                    "papers": len(c["papers"])})
    return out
