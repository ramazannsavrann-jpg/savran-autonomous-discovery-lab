"""Rakip / alternatif teknoloji takibi.

Her proje `competitors:` listesinde rakip ve alternatifleri tanımlar (GitHub deposu ve/veya Hugging Face
modeli). Günlük anlık görüntü: GitHub (yıldız, fork, açık konu, son push, son sürüm, lisans) ve HF
(indirme, beğeni). Karşılaştırma: önceki anlık görüntüye göre değişim + haftalık kayıtlarda anılma sayısı.
Yalnız ölçülen veri tutulur; teknik üstünlük iddiası yazılmaz. Anahtarsız API kullanılır.
"""
from __future__ import annotations

import datetime as dt
import json
import re
from pathlib import Path

from lab.config import Lab
from lab.http import BudgetExceeded, Client

SNAP_DIR = Path("research") / "competitors"
GH = "https://api.github.com/repos/"
HF = "https://huggingface.co/api/models/"


def entries(lab: Lab) -> list[dict]:
    out = []
    for pid, p in lab.projects.items():
        for c in (getattr(p, "competitors", None) or []):
            out.append({**c, "project": pid})
    return out


def _github(client, repo: str) -> dict:
    d = client.get_json(GH + repo, headers={"Accept": "application/vnd.github+json"})
    m = {"stars": d.get("stargazers_count"), "forks": d.get("forks_count"),
         "open_issues": d.get("open_issues_count"), "pushed_at": (d.get("pushed_at") or "")[:10] or None,
         "license": (d.get("license") or {}).get("spdx_id"), "archived": d.get("archived", False)}
    try:
        rel = client.get_json(GH + repo + "/releases/latest", headers={"Accept": "application/vnd.github+json"})
        m["latest_release"] = rel.get("tag_name")
        m["release_date"] = (rel.get("published_at") or "")[:10] or None
    except BudgetExceeded:
        raise
    except Exception:  # sürüm yayımlamayan depolar 404 döner
        m["latest_release"] = None
        m["release_date"] = None
    return m


def _hf(client, model: str) -> dict:
    d = client.get_json(HF + model)
    return {"hf_downloads": d.get("downloads"), "hf_likes": d.get("likes"),
            "hf_last_modified": (d.get("lastModified") or "")[:10] or None}


def snapshot(lab: Lab, client: Client | None = None, today: dt.date | None = None) -> dict:
    b = lab.budget
    client = client or Client(b.get("max_competitor_requests", 50), 1.5, b["http_timeout_seconds"])
    today = today or dt.date.today()
    snap = {"date": today.isoformat(), "items": [], "errors": []}
    for c in entries(lab):
        item = {"name": c["name"], "project": c["project"], "kind": c.get("kind", "alternative"),
                "github": c.get("github"), "huggingface": c.get("huggingface")}
        try:
            if c.get("github"):
                item.update(_github(client, c["github"]))
            if c.get("huggingface"):
                item.update(_hf(client, c["huggingface"]))
        except BudgetExceeded as e:
            snap["errors"].append({"name": c["name"], "error": str(e)})
            snap["items"].append(item)
            break
        except Exception as e:
            item["error"] = f"{type(e).__name__}: {e}"[:200]
            snap["errors"].append({"name": c["name"], "error": item["error"]})
        snap["items"].append(item)
    snap["requests"] = client.count
    d = lab.root / SNAP_DIR
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{today.isoformat()}.json").write_text(json.dumps(snap, ensure_ascii=False, indent=1) + "\n",
                                                 encoding="utf-8")
    return snap


def load_snapshots(lab: Lab) -> list[dict]:
    out = []
    for f in sorted((lab.root / SNAP_DIR).glob("*.json")):
        try:
            out.append(json.loads(f.read_text(encoding="utf-8")))
        except json.JSONDecodeError:
            continue
    return out


def _mentions(name: str, recs: list[dict]) -> int:
    pat = re.compile(r"(?<![a-z0-9])" + re.escape(name.lower()) + r"(?![a-z0-9])")
    return sum(1 for r in recs if pat.search(f"{r.get('title', '')} {r.get('summary', '')}".lower()))


def compare(lab: Lab, end: dt.date, records: dict[str, list[dict]] | None = None) -> list[dict]:
    """`end` tarihine kadarki son anlık görüntüyü, ondan ≥ 6 gün önceki ile karşılaştırır."""
    snaps = [s for s in load_snapshots(lab) if s.get("date", "") <= end.isoformat()]
    if not snaps:
        return []
    cur = snaps[-1]
    cur_d = dt.date.fromisoformat(cur["date"])
    prev = next((s for s in reversed(snaps[:-1])
                 if dt.date.fromisoformat(s["date"]) <= cur_d - dt.timedelta(days=6)), None) \
        or (snaps[-2] if len(snaps) > 1 else None)
    prev_by = {(i["project"], i["name"]): i for i in (prev or {}).get("items", [])}
    rows = []
    for it in cur["items"]:
        p = prev_by.get((it["project"], it["name"]), {})
        row = {**it, "snapshot": cur["date"], "previous_snapshot": prev["date"] if prev else None}
        for k in ("stars", "forks", "hf_downloads", "hf_likes"):
            if isinstance(it.get(k), int) and isinstance(p.get(k), int):
                row[f"{k}_delta"] = it[k] - p[k]
        if records is not None:
            row["mentions"] = _mentions(it["name"], records.get(it["project"], []))
        rows.append(row)
    return rows
