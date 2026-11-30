"""Algoritma fırsatı tespiti ve deney önerisi üretimi (ağsız; yalnız inbox kayıtlarını okur).

Fırsat puanı açıklanabilir sinyallerin toplamıdır (her sinyal kanıt metniyle saklanır):
  - nicel iddia: "3.1x speedup", "43.7 percent lower", "2.2 times fewer"… (sayı + birim + karşılaştırma sözcüğü)
  - karmaşıklık ifadesi: O(n log n) gibi
  - yenilik ifadesi: novel, first, outperforms, state-of-the-art, lower bound…
  - tekrar üretilebilirlik: açık kod / veri (github.com, "code available", kaynak GitHub/HF/Zenodo)
  - etki: OpenAlex atıf sayısı, Hugging Face indirme (log ölçek)
  - proje alakası: anahtar kelime puanı
Fırsatlar sınıf E'dir (test edilmemiş dış iddia). Öneriler otomatik ÇALIŞTIRILMAZ: mevcut izinli bir deneye
eşleşirse o önerilir; değilse "yeni deney modülü = PR + sahibin onayı" yazılır.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import math
import re
from pathlib import Path

import yaml

from lab.config import Lab

NUM = r"(\d{1,3}(?:,\d{3})+|\d+(?:[.,]\d+)?)"
UNIT = r"(x|×|times|%|percent|percentage points)"
COMPARATIVE = re.compile(
    r"speed-?ups?|faster|slower|lower|fewer|less|higher|more|reduc\w*|sav\w*|improv\w*|efficien\w*|"
    r"compress\w*|throughput|better|smaller|larger|gain|over (?:a |the )?(?:baseline|prior|state)|than", re.I)
CLAIM_RE = re.compile(rf"(?<![\w.]){NUM}\s*(?:--|–|-|to)?\s*(?:\d+(?:\.\d+)?\s*)?{UNIT}(?![a-z])", re.I)
COMPLEXITY_RE = re.compile(r"\bO\((?:[^()]|\([^()]*\)){1,40}\)")
NOVELTY_RE = re.compile(r"\bnovel\b|\bfirst\b|state[- ]of[- ]the[- ]art|\boutperform\w*|\bnew (?:lower|upper) bound|"
                        r"\btight bound|\bbreakthrough|\bsurpass\w*", re.I)
CODE_RE = re.compile(r"github\.com/|code (?:is |will be )?(?:publicly )?(?:available|released)|open[- ]sourced?\b",
                     re.I)
METRICS = {"energy": r"energy|power|watt|\bwh\b|joule|edp", "speed": r"speed|faster|latency|throughput|runtime|\btime(?!s)\b|time-to|fps",
           "resource": r"area|lut|memory|size|compress|footprint|token|parameter|cost|operation|mac\b",
           "quality": r"accura|performance|point|error|precision|f1|bleu|score|success rate"}

# Mevcut izinli deneylerin konu sözcükleri (öneriyi doğrudan ölçülebilir deneye bağlamak için).
EXPERIMENT_TOPICS = {
    "sha256d_software": ["sha-256", "sha256", "bitcoin", "mining", "hash"],
    "sieve_compare": ["prime", "sieve", "eratosthenes"],
    "collatz_records": ["collatz", "3n+1"],
}


def _num(s: str) -> float | None:
    if re.fullmatch(r"\d{1,3}(?:,\d{3})+", s):  # 1,061 → binlik ayracı
        s = s.replace(",", "")
    try:
        return float(s.replace(",", "."))
    except ValueError:
        return None


def extract_claims(text: str) -> list[dict]:
    """Nicel iddiaları çıkarır. Yanında karşılaştırma sözcüğü olmayan sayılar sayılmaz."""
    out, seen = [], set()
    for m in CLAIM_RE.finditer(text):
        val = _num(m.group(1))
        if val is None or val <= 0:
            continue
        ctx = text[max(0, m.start() - 50): m.end() + 50]
        after = text[m.end(): m.end() + 50]
        unit = m.group(2).lower()
        unit = "x" if unit in ("x", "×", "times") else ("pp" if "points" in unit else "%")
        if not COMPARATIVE.search(after if unit == "x" else ctx):
            continue
        if unit == "%" and val > 100 and not re.search(r"more|higher|faster|improv", after, re.I):
            continue
        # Metrik önce sayının hemen arkasından okunur (ör. "165x speedup … power" → hız), sonra bağlamdan.
        near = text[m.end(): m.end() + 35]
        metric = next((k for k, p in METRICS.items() if re.search(p, near, re.I)), None) \
            or next((k for k, p in METRICS.items() if re.search(p, ctx, re.I)), "other")
        if unit != "x" and metric == "other" and not COMPARATIVE.search(text[m.end(): m.end() + 25]):
            continue  # metriği belirsiz ve hemen ardından karşılaştırma gelmeyen yüzde: iddia sayılmaz
        key = (round(val, 3), unit, metric)
        if key in seen:
            continue
        seen.add(key)
        out.append({"value": val, "unit": unit, "metric": metric, "text": " ".join(ctx.split())})
    return out


def analyse(rec: dict, project: str) -> dict:
    text = f"{rec.get('title', '')}. {rec.get('summary', '')}"
    meta = rec.get("meta") or {}
    claims = extract_claims(text)
    complexity = sorted(set(COMPLEXITY_RE.findall(text)))[:3]
    novelty = sorted({m.group(0).lower() for m in NOVELTY_RE.finditer(text)})
    code = bool(CODE_RE.search(text)) or rec.get("source") in ("github", "huggingface", "zenodo")
    cites = meta.get("cited_by_count") or 0
    downloads = meta.get("downloads") or 0
    relevance = (rec.get("projects") or {}).get(project, 0)
    parts = {
        "relevance": relevance,
        "claims": min(sum(3 if c["unit"] == "x" else (2 if c["metric"] != "other" else 1) for c in claims), 9),
        "complexity": 2 if complexity else 0,
        "novelty": min(len(novelty), 2),
        "reproducible": 2 if code else 0,
        "impact": round(math.log2(1 + cites) + 0.5 * math.log10(1 + downloads), 2),
    }
    return {"title": rec.get("title"), "url": rec.get("url"), "source": rec.get("source"),
            "reliability": rec.get("reliability"), "published": rec.get("published"),
            "score": round(sum(parts.values()), 2), "score_parts": parts, "claims": claims,
            "complexity": complexity, "novelty": novelty, "code_available": code, "cited_by_count": cites,
            "evidence_class": "E"}


def _recent(lab: Lab, project: str, days: int, today: dt.date) -> list[dict]:
    recs = []
    for i in range(days):
        f = lab.root / "research" / "inbox" / (today - dt.timedelta(days=i)).isoformat() / f"{project}.json"
        if f.exists():
            try:
                recs += json.loads(f.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                continue
    return recs


def find(lab: Lab, days: int = 7, top: int = 10, today: dt.date | None = None) -> dict:
    today = today or dt.date.today()
    result = {"date": today.isoformat(), "days": days, "projects": {}}
    for pid in lab.projects:
        seen, items = set(), []
        for r in _recent(lab, pid, days, today):
            if r.get("url") in seen:
                continue
            seen.add(r.get("url"))
            a = analyse(r, pid)
            if a["claims"] or a["complexity"]:  # ölçülebilir bir şey söyleyen kayıtlar
                items.append(a)
        items.sort(key=lambda a: (-a["score"], a["title"] or ""))
        result["projects"][pid] = items[:top]
    d = lab.root / "research" / "opportunities"
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{today.isoformat()}.json").write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n",
                                                 encoding="utf-8")
    return result


def _matching_experiment(lab: Lab, opp: dict) -> str | None:
    text = f"{opp['title']} {' '.join(c['text'] for c in opp['claims'])}".lower()
    allowed = lab.config["experiments"]["allowed"]
    for name, words in EXPERIMENT_TOPICS.items():
        if name in allowed and any(w in text for w in words):
            return name
    return None


def propose(lab: Lab, opps: dict, per_project: int = 3, today: dt.date | None = None) -> list[Path]:
    """En iyi fırsatlardan deney önerisi taslakları yazar (her kaynak bir kez önerilir)."""
    today = today or dt.date.today()
    base = lab.root / "research" / "proposals"
    idx_path = base / "index.json"
    idx = json.loads(idx_path.read_text(encoding="utf-8")) if idx_path.exists() else {}
    written = []
    for pid, items in opps["projects"].items():
        n = 0
        for o in items:
            if n >= per_project or not o["claims"]:
                continue
            key = hashlib.sha1((o["url"] or o["title"] or "").encode()).hexdigest()[:12]
            if key in idx:
                continue
            c = max(o["claims"], key=lambda c: (c["metric"] != "other", c["unit"] == "x", c["value"]))
            exp = _matching_experiment(lab, o)
            pid_dir = base / pid
            pid_dir.mkdir(parents=True, exist_ok=True)
            num = len(list(pid_dir.glob("P-*.yaml"))) + 1
            prop_id = f"P-{pid}-{today:%Y%m%d}-{num:02d}"
            claim_txt = f"{c['value']:g}{'×' if c['unit'] == 'x' else ' ' + c['unit']} ({c['metric']})"
            doc = {
                "id": prop_id, "project": pid, "status": "proposed", "evidence_class": "E",
                "created": today.isoformat(),
                "source": {"title": o["title"], "url": o["url"], "reliability": o["reliability"],
                           "published": o["published"], "cited_by_count": o["cited_by_count"]},
                "claim": {"text": c["text"], "value": c["value"], "unit": c["unit"], "metric": c["metric"]},
                "opportunity_score": o["score"], "score_parts": o["score_parts"],
                "question": f"Kaynaktaki iddia ({claim_txt}) bizim ölçüm ortamımızda yeniden üretilebilir mi, "
                            "ve SAVRAN hedefine uyarlanabilir mi?",
                "experiment": (
                    {"type": "mevcut-izinli-deney", "name": exp,
                     "command": f"python -m lab experiment run {exp} --force"} if exp else
                    {"type": "yeni-modul-gerekli",
                     "note": "lab/experiments/modules/ altına yeni modül + config izin listesi: PR + sahibin onayı. "
                             "İnternetten bulunan kod çalıştırılmaz; yöntem kaynaktan okunup yeniden yazılır."}),
                "baseline": "Kaynaktaki temel yöntem ya da laboratuvardaki mevcut klasik varyant",
                "success_criterion": (f"İddia edilen {claim_txt} değerinin en az yarısı, ≥ 3 tekrarda, değişim katsayısı "
                                      "< %10 ile ölçülür (aynı makinede, aynı parametre)."),
                "failure_modes": ["iddia yalnız kaynağın donanımına/veri setine özgü",
                                  "temel yöntem zayıf seçilmiş (adil olmayan karşılaştırma)",
                                  "ölçüm gürültüsü farkı örtüyor"],
                "next_step": f"python -m lab hypothesis new {pid} \"{(o['title'] or '')[:60]}\" --source {o['url']}",
            }
            p = pid_dir / f"{prop_id}.yaml"
            p.write_text(yaml.safe_dump(doc, allow_unicode=True, sort_keys=False, width=110), encoding="utf-8")
            idx[key] = {"id": prop_id, "url": o["url"], "created": today.isoformat()}
            written.append(p)
            n += 1
    base.mkdir(parents=True, exist_ok=True)
    idx_path.write_text(json.dumps(idx, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    return written
