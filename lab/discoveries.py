"""Keşif kapısı: research/discoveries/ altına yalnız kanıt kriterlerini geçen hipotez yazılır.

Kriterler (hepsi gerekli):
  1. Hipotez geçerli (lab.hypothesis.validate_doc), durum `supported`, kanıt sınıfı A, B ya da C.
  2. `result` alanı: experiment (izinli), metric, threshold, direction (">=" ya da "<="), runner (isteğe bağlı).
  3. O deneyin aynı kod + parametre + ortam grubunda n ≥ 3 başarılı ölçüm ve CV < %10.
  4. Ortalama, eşiği `direction` yönünde geçiyor.
  5. `novelty: new` — bilinen bir tekniğin yeniden üretimi (`novelty: known`) doğrulanmış referanstır, keşif değildir.
Geçmeyen hipotez için nedenler raporlanır; dosya yazılmaz. Keşif uydurulamaz: kayıt ölçümden üretilir.
"""
from __future__ import annotations

import datetime as dt
from pathlib import Path

import yaml

from lab import hypothesis, stats
from lab.config import Lab

OK_EVIDENCE = {"A", "B", "C"}


def evaluate(lab: Lab, doc: dict) -> tuple[bool, list[str], dict | None]:
    reasons: list[str] = []
    allowed = set(lab.config["experiments"]["allowed"])
    reasons += hypothesis.validate_doc(doc, allowed)
    if doc.get("status") != "supported":
        reasons.append(f"durum 'supported' değil ({doc.get('status')})")
    if doc.get("evidence_class") not in OK_EVIDENCE:
        reasons.append(f"kanıt sınıfı A/B/C değil ({doc.get('evidence_class')})")
    if doc.get("novelty") != "new":
        reasons.append(f"novelty 'new' değil ({doc.get('novelty')!r}): bilinen tekniğin yeniden üretimi keşif "
                       "sayılmaz (doğrulanmış referans olarak kalır)")
    res = doc.get("result") or {}
    exp, metric, thr, direction = res.get("experiment"), res.get("metric"), res.get("threshold"), res.get("direction")
    if exp not in allowed:
        reasons.append(f"result.experiment izinli deney değil: {exp!r}")
    if not metric or not isinstance(thr, (int, float)) or direction not in (">=", "<="):
        reasons.append("result: metric, threshold (sayı) ve direction ('>=' / '<=') gerekli")
    if reasons:
        return False, reasons, None
    best = None
    for g in stats.groups(lab, exp):
        if res.get("runner") and g["runner"] != res["runner"]:
            continue
        m = g["metrics"].get(metric)
        if m and (best is None or m["n"] > best[1]["n"]):
            best = (g, m)
    if best is None:
        return False, [f"{exp} için '{metric}' ölçümü yok"], None
    g, m = best
    if not m["enough"]:
        reasons.append(f"yetersiz tekrar: n={m['n']} (en az {stats.MIN_N})")
    if not m["stable"]:
        reasons.append(f"ölçüm kararsız: CV={m['cv'] if m['cv'] is None else round(m['cv'] * 100, 1)}% "
                       f"(en çok {int(stats.MAX_CV * 100)}%)")
    passed = m["mean"] >= thr if direction == ">=" else m["mean"] <= thr
    if not passed:
        reasons.append(f"eşik geçilmedi: ortalama {m['mean']:.4g} {direction} {thr} değil")
    return not reasons, reasons, {"group": g, "metric": m}


def _render(doc: dict, ev: dict, today: dt.date) -> str:
    g, m = ev["group"], ev["metric"]
    r = doc["result"]
    return "\n".join([
        f"# Keşif: {doc['title']}", "",
        f"- Hipotez: `{doc['id']}` ({doc['project']}) · kanıt sınıfı **{doc['evidence_class']}** · kayıt: {today}",
        f"- Sonuç: `{r['experiment']}` / `{r['metric']}` ortalama **{m['mean']:.6g}** "
        f"(n={m['n']}, sd={m['stdev']:.3g}, CV={m['cv'] * 100:.2f}%) {r['direction']} eşik {r['threshold']}",
        f"- Ortam: {g['runner']} · parmak izi {g['fingerprint']} · parametreler `{g['params']}`",
        "", "## Problem", "", str(doc["problem"]), "", "## Önerilen yöntem", "", str(doc["proposed_method"]),
        "", "## Algoritma", "", str((doc.get("algorithm") or {}).get("definition")), "",
        "```", str((doc.get("algorithm") or {}).get("pseudocode")), "```", "",
        "## Sınırlar", "", *[f"- {x}" for x in doc.get("failure_modes") or []], "",
        "> Bu kayıt `python -m lab discoveries` ile ölçümlerden üretildi; elle düzenlenmez.", ""])


def check(lab: Lab, write: bool = True, today: dt.date | None = None) -> list[dict]:
    today = today or dt.date.today()
    out = []
    for p in sorted((lab.root / "research" / "hypotheses").rglob("*.yaml")):
        try:
            doc = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
        except yaml.YAMLError as e:
            out.append({"file": str(p.relative_to(lab.root)), "ok": False, "reasons": [f"YAML hatası: {e}"]})
            continue
        if doc.get("status") != "supported":
            continue  # yalnız 'supported' hipotezler keşif adayıdır
        ok, reasons, ev = evaluate(lab, doc)
        item = {"file": str(p.relative_to(lab.root)), "id": doc.get("id"), "ok": ok, "reasons": reasons}
        if ok and write:
            d = lab.root / "research" / "discoveries"
            d.mkdir(parents=True, exist_ok=True)
            target: Path = d / f"{doc['id']}.md"
            target.write_text(_render(doc, ev, today), encoding="utf-8")
            item["written"] = str(target.relative_to(lab.root))
        out.append(item)
    return out
