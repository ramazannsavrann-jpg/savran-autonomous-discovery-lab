"""Mobil kontrol paneli verisi: research/ + reports/ → tek `dashboard.json` (site/ bunu okur).

Yalnız depodaki kayıtlardan üretilir; dış istek yapmaz, gizli bilgi içermez (anahtarlar zaten kayda girmez).
Sayılar kayıtlardan sayılır; hiçbir değer tahmin edilmez. Her bölüm kendi kanıt sınıfını taşır.
"""
from __future__ import annotations

import datetime as dt
import json
import re
from pathlib import Path

import yaml

from lab.config import Lab

SCHEMA = 1


def _jsonl(p: Path, last: int | None = None) -> list[dict]:
    if not p.exists():
        return []
    out = []
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return out[-last:] if last else out


def _json(p: Path):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def _next_steps(root: Path, n: int = 4) -> list[str]:
    """HANDOFF.md 'Sıradaki işler' bölümündeki ilk maddeler (laboratuvarın odağı)."""
    p = root / "HANDOFF.md"
    if not p.exists():
        return []
    text = p.read_text(encoding="utf-8")
    m = re.search(r"^## Sıradaki işler.*?$(.*?)(?=^## |\Z)", text, re.M | re.S)
    if not m:
        return []
    items, cur = [], None
    for line in m.group(1).splitlines():
        if re.match(r"^(\*\*)?[A-Z0-9]+[.)]", line.strip()):
            if cur:
                items.append(cur)
            cur = line.strip()
        elif cur and line.strip() and len(cur) < 400:
            cur += " " + line.strip()
    if cur:
        items.append(cur)
    return [re.sub(r"\s+", " ", i)[:320] for i in items[:n]]


def _hypotheses(root: Path) -> list[dict]:
    out = []
    for f in sorted((root / "research" / "hypotheses").rglob("H-*.yaml")):
        try:
            d = yaml.safe_load(f.read_text(encoding="utf-8")) or {}
        except yaml.YAMLError:
            continue
        out.append({k: d.get(k) for k in ("id", "project", "title", "status", "evidence_class", "novelty",
                                          "expected_advantage", "success_criterion")} | {"file": str(f.relative_to(root))})
    return out


def _gaps(root: Path) -> dict:
    d = root / "research" / "gaps"
    runs = sorted(p for p in d.glob("20*.json")) if d.exists() else []
    latest = []
    if runs:
        data = _json(runs[-1]) or {}
        for s in data.get("seeds", []):
            for g in (s.get("gaps") or [])[:5]:
                tc = g.get("text_check") or {}
                latest.append({"a": g.get("a"), "c": g.get("c"), "gap_ratio": g.get("gap_ratio"),
                               "observed": g.get("observed"), "predicted": g.get("path_predicted"),
                               "verdict": tc.get("verdict"), "p": tc.get("p_value"),
                               "artifact_risk": g.get("artifact_risk")})
    bt = _json(d / "backtest-2018-all.json") if d.exists() else None
    return {"latest_file": runs[-1].name if runs else None, "evidence_class": "E", "items": latest[:30],
            "backtest": {"cutoff": bt.get("cutoff"), "post_end": bt.get("post_end"), "seeds": len(bt.get("seeds", [])),
                         "summary": bt.get("summary"), "method": bt.get("method"), "evidence_class": "B"} if bt else None}


def _formulas(root: Path) -> dict:
    d = root / "research" / "conjectures"
    docs = [x for x in (_json(p) for p in sorted(d.glob("EXP-*.json"))) if x] if d.exists() else []
    from lab import pcf_proof
    profiles, cands, known, proved_cands = [], [], 0, []
    for doc in docs:
        conj = doc.get("conjectures") or []
        lit = doc.get("literature_check") or {}
        pc = doc.get("proof_check") or {}
        unk = [c for c in conj if pcf_proof.is_open_candidate(c)]
        known += lit.get("known_in_dictionary", 0)
        profiles.append({"id": doc.get("experiment_id"), "profile": doc.get("profile"), "status": doc.get("status"),
                         "scanned": (doc.get("metrics") or {}).get("pcfs_scanned"), "formulas": len(conj),
                         "in_dictionary": lit.get("known_in_dictionary"), "proved": pc.get("proved"),
                         "unknown": len(unk)})
        for c in unk:
            pr = c.get("proof") or {}
            cands.append({"formula": c.get("formula"), "value": c.get("value"), "digits": c.get("digits_matched"),
                          "experiment": doc.get("experiment_id"), "proof": pr.get("status"),
                          "evidence_class": "C (sayısal), yenilik E"})
        for c in conj:  # sözlükte olmayıp Euler tipi ispatlananlar: A, yeni değil
            pr = c.get("proof") or {}
            if (not (c.get("literature") or {}).get("status", "").startswith("bilinen")
                    and pcf_proof.is_proved(pr) and pr.get("euler_type")):
                proved_cands.append({"formula": c.get("formula"), "value": (pr.get("closed_form") or {}).get("value"),
                                     "proof": pr.get("status"), "evidence_class": "A (ispatlı), yenilik yok"})
    seen, uniq = set(), []
    for x in proved_cands:
        if x["formula"] not in seen:
            seen.add(x["formula"])
            uniq.append(x)
    return {"profiles": profiles, "candidates": cands[:20], "proved_not_in_dictionary": uniq[:20],
            "known_in_dictionary": known}


def _experiments(root: Path) -> list[dict]:
    out = []
    for p in sorted((root / "research" / "results").glob("*.jsonl")):
        rows = _jsonl(p)
        if not rows:
            continue
        last = rows[-1]
        ok = sum(r.get("status") == "ok" for r in rows)
        metrics = {k: v for k, v in (last.get("metrics") or {}).items() if isinstance(v, (int, float, bool))}
        out.append({"experiment": p.stem, "runs": len(rows), "ok": ok, "failed": len(rows) - ok,
                    "last_id": last.get("id"), "last_status": last.get("status"), "last_started": last.get("started"),
                    "runner": (last.get("environment") or {}).get("runner"), "wall_seconds": last.get("wall_seconds"),
                    "metrics": dict(list(metrics.items())[:8])})
    return out


def _stats(lab: Lab) -> list[dict]:
    from lab import stats
    out = []
    for g in stats.all_groups(lab):
        ms = {k: {"mean": round(v["mean"], 6), "cv": round(v["cv"], 4) if v.get("cv") is not None else None,
                  "n": v["n"], "stable": v.get("stable")}
              for k, v in (g.get("metrics") or {}).items() if isinstance(v, dict) and v.get("mean") is not None}
        out.append({"experiment": g["experiment"], "runner": g.get("runner"), "runs": g.get("runs"),
                    "last": g.get("last"), "metrics": dict(list(ms.items())[:6])})
    return out


def _prizes(root: Path) -> dict | None:
    cat = _json(root / "research" / "prizes" / "erdos-catalog.json")
    if not cat:
        return None
    return {"date": cat.get("date"), "source": cat.get("source"), "totals": cat.get("totals"), "note": cat.get("note"),
            "problems": (cat.get("problems") or [])[:20]}


def _weekly(root: Path) -> dict | None:
    reps = sorted((root / "reports" / "weekly").glob("*.md"))
    if not reps:
        return None
    text = reps[-1].read_text(encoding="utf-8")
    return {"file": reps[-1].name, "markdown": text[:60000], "truncated": len(text) > 60000,
            "all": [r.stem for r in reps][-12:]}


def build(lab: Lab, now: dt.datetime | None = None) -> dict:
    root = lab.root
    R = root / "research"
    now = now or dt.datetime.now(dt.timezone.utc)
    scans = _jsonl(R / "scan-log.jsonl")
    runs = _jsonl(R / "actions-log.jsonl")
    index = _json(R / "index.json") or {}
    n_records = len(index) if isinstance(index, (dict, list)) else 0
    exps = list((R / "experiments").glob("EXP-*.json")) if (R / "experiments").exists() else []
    failed = sorted(p.name for p in (R / "failed-attempts").glob("*.md")) if (R / "failed-attempts").exists() else []
    hyps = _hypotheses(root)
    gaps = _gaps(root)
    formulas = _formulas(root)
    experiments = _experiments(root)
    month = now.strftime("%Y-%m")
    minutes = sum(int(r.get("billed_minutes") or 0) for r in runs if str(r.get("ts", "")).startswith(month))
    last_scan = scans[-1] if scans else {}
    return {
        "schema": SCHEMA,
        "generated_at": now.isoformat(timespec="seconds"),
        "repo": "ramazannsavrann-jpg/savran-autonomous-discovery-lab",
        "focus": _next_steps(root),
        "totals": {"records": n_records, "scans": len(scans), "experiments": len(exps),
                   "experiments_failed": sum(e["failed"] for e in experiments), "hypotheses": len(hyps),
                   "gap_items": len(gaps["items"]), "formula_candidates": len(formulas["candidates"]),
                   "failed_attempts": len(failed),
                   "discoveries": len(list((R / "discoveries").glob("*.md"))) if (R / "discoveries").exists() else 0,
                   "actions_minutes_this_month": minutes},
        "scans": [{"date": s.get("date"), "requests": s.get("requests"), "fetched": s.get("fetched"),
                   "new": s.get("new"), "duplicates": s.get("duplicates"), "errors": len(s.get("errors") or [])}
                  for s in scans[-14:]][::-1],
        "last_scan_errors": [{"source": e.get("source"), "project": e.get("project"), "error": str(e.get("error"))[:160]}
                             for e in (last_scan.get("errors") or [])[:10]],
        "hypotheses": hyps,
        "gaps": gaps,
        "formulas": formulas,
        "experiments": experiments,
        "stats": _stats(lab),
        "failed_attempts": failed[-20:][::-1],
        "workflows": [{k: r.get(k) for k in ("ts", "workflow", "status", "seconds", "billed_minutes", "url")}
                      for r in runs[-25:]][::-1],
        "weekly": _weekly(root),
        "prizes": _prizes(root),
        "contests": _json(root / "research" / "contests" / "latest.json"),
        "evidence_legend": {"A": "bilimsel olarak kanıtlanmış", "B": "gerçek deneyle doğrulanmış",
                            "C": "simülasyon/sayısal destek", "D": "teorik olarak mümkün hipotez",
                            "E": "test edilmemiş fikir", "F": "mevcut bilgiyle mümkün görünmüyor"},
    }


def write(lab: Lab, out: Path) -> dict:
    d = build(lab)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return d
