"""Araştırma taraması: kaynakları sorgula → normalleştir → tekrarları ayıkla →
projelere sınıflandır → research/inbox/ altına kalıcı kaydet."""
from __future__ import annotations

import datetime as dt
import json
import traceback
from pathlib import Path

from lab import sources
from lab.config import Lab
from lab.http import BudgetExceeded, Client
from lab.records import Record, keys
from lab.classify import classify

INDEX = Path("research") / "index.json"


def load_index(lab: Lab) -> dict:
    p = lab.root / INDEX
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def save_index(lab: Lab, idx: dict) -> None:
    p = lab.root / INDEX
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(idx, ensure_ascii=False, indent=0, sort_keys=True) + "\n", encoding="utf-8")


def scan(lab: Lab, client: Client | None = None, today: dt.date | None = None,
         only_project: str | None = None, only_source: str | None = None) -> dict:
    b = lab.budget
    client = client or Client(b["max_queries_per_run"], b["request_delay_seconds"], b["http_timeout_seconds"])
    today = today or dt.date.today()
    idx = load_index(lab)
    stats = {"date": today.isoformat(), "requests": 0, "fetched": 0, "new": 0,
             "duplicates": 0, "errors": [], "per_project": {}}
    new_by_project: dict[str, list[Record]] = {}

    for pid, proj in lab.projects.items():
        if only_project and pid != only_project:
            continue
        for sname, mod in sources.ALL.items():
            scfg = lab.config["sources"].get(sname, {})
            if not scfg.get("enabled") or (only_source and sname != only_source):
                continue
            for q in proj.queries.get(sname, []):
                try:
                    recs = mod.search(client, scfg, q, b["max_results_per_query"])
                except BudgetExceeded as e:
                    stats["errors"].append({"source": sname, "query": q, "error": str(e)})
                    return _finish(lab, idx, stats, new_by_project, client)
                except Exception as e:  # tek kaynak hatası taramayı durdurmaz
                    stats["errors"].append({"source": sname, "project": pid, "query": q,
                                            "error": f"{type(e).__name__}: {e}"[:300],
                                            "trace": traceback.format_exc(limit=2)[-500:]})
                    continue
                stats["fetched"] += len(recs)
                for r in recs:
                    ks = keys(r)
                    hit = next((idx[k] for k in ks if k in idx), None)
                    if hit:
                        stats["duplicates"] += 1
                        continue
                    r.projects = classify(r, lab.projects, origin=pid)
                    if scfg.get("require_keyword_match") and r.projects.get(pid, 0) <= 1:
                        # Genel akışlardan (ör. RFC, blog) yalnız projeyle ilgili girdiler alınır.
                        stats["filtered"] = stats.get("filtered", 0) + 1
                        continue
                    ref = {"first_seen": today.isoformat(), "source": r.source, "title": r.title[:120]}
                    for k in ks:
                        idx[k] = ref
                    for p2 in r.projects:
                        new_by_project.setdefault(p2, []).append(r)
                    stats["new"] += 1
    return _finish(lab, idx, stats, new_by_project, client)


def _finish(lab, idx, stats, new_by_project, client) -> dict:
    stats["requests"] = client.count
    day = stats["date"]
    out = lab.root / "research" / "inbox" / day
    for pid, recs in new_by_project.items():
        out.mkdir(parents=True, exist_ok=True)
        recs = sorted(recs, key=lambda r: (-r.projects.get(pid, 0), r.published or ""))
        jpath = out / f"{pid}.json"
        prev = json.loads(jpath.read_text(encoding="utf-8")) if jpath.exists() else []
        allrecs = prev + [r.to_dict() for r in recs]
        jpath.write_text(json.dumps(allrecs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        (out / f"{pid}.md").write_text(_md(lab, pid, day, allrecs), encoding="utf-8")
        stats["per_project"][pid] = len(allrecs)
    save_index(lab, idx)
    log = lab.root / "research" / "scan-log.jsonl"
    with log.open("a", encoding="utf-8") as f:
        f.write(json.dumps({k: v for k, v in stats.items()}, ensure_ascii=False) + "\n")
    return stats


def _md(lab: Lab, pid: str, day: str, recs: list[dict]) -> str:
    p = lab.projects[pid]
    lines = [f"# {p.name} — yeni kayıtlar ({day})", "",
             f"{len(recs)} yeni kayıt. Puan = proje anahtar kelime eşleşmesi. "
             "Güvenilirlik: preprint = hakemsiz ön baskı, indexed-publication = DOI kayıtlı yayın, "
             "open-source-code = kod deposu (çalıştırılmadı), open-dataset = açık veri arşivi, "
             "model-hub = model/veri seti kaydı, official-doc = resmî duyuru/dokümantasyon.", ""]
    for r in recs:
        lines.append(f"## [{r['title']}]({r['url']})")
        lines.append(f"- Kaynak: {r['source']} · güvenilirlik: {r['reliability']} · tarih: {r['published'] or 'bilinmiyor'}"
                     f" · puan: {r['projects'].get(pid, 0)}")
        if r.get("authors"):
            lines.append(f"- Yazar: {', '.join(r['authors'][:4])}{' …' if len(r['authors']) > 4 else ''}")
        others = [k for k in r["projects"] if k != pid]
        if others:
            lines.append(f"- Çapraz fırsat: {', '.join(others)}")
        if r.get("summary"):
            lines.append(f"- Özet: {r['summary'][:400]}{'…' if len(r['summary']) > 400 else ''}")
        lines.append("")
    return "\n".join(lines)
