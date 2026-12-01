"""Küresel boşluk madenciliği — dünya literatüründe "olması beklenen ama olmayan" kavram bağlantıları.

Küçük örneklemle literatür tabanlı keşif (lab/lbd.py) bilineni yeniden bulur: örneklemde birlikte geçmeyen
çiftler dünyada çoğunlukla zaten bağlıdır (ölçüldü: 40/40, bkz. research/failed-attempts/ANALIZ-*-lbd-*.md).
Bu modül ağı doğrudan dünyadan kurar (OpenAlex, ~300 milyon eser; `group_by=keywords.id` ile bir kavramın
en sık birlikte geçtiği 200 kavram tek istekte gelir):

  1. A'nın küresel komşuları B (P(B|A) en yüksek m kavram)
  2. Her B'nin komşuları C;  C ∉ komşu(A)
  3. Yol puanı: Σ_B P(B|A)·P(C|B)  (iki adımlı rastgele yürüyüş olasılığı)
  4. En iyi adaylar için gerçek A–C birlikte geçme sayısı ve rastlantı beklentisi E = n(A)·n(C)/N
  5. Yol öngörüsü P = n(A)·yol puanı: A'yı inceleyen eserler komşularının davranışına göre C'yi kaç kez anmalıydı?
     Boşluk oranı = (P + 1) / (gözlenen + 1). Büyük oran = komşuları güçlüce bağlıyken A–C neredeyse hiç
     çalışılmamış. (Rastlantı beklentisi E konular kümelendiği için çok düşüktür; yalnız bilgi olarak verilir.)

Sonuçlar sınıf E (test edilmemiş hipotez). Maliyet: OpenAlex istek başına ~$0,0001; anahtarsız kullanımda
ücret çıkmaz (hesap/ödeme yöntemi yok); istek sayısı config ile sınırlı.
"""
from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

from lab.config import Lab

GAPS_DIR = Path("research") / "gaps"
WORKS = "https://api.openalex.org/works"
KEYWORDS = "https://api.openalex.org/keywords"


class Budget(Exception):
    pass


class OA:
    """OpenAlex için ince sarmalayıcı (Client ile istek sayısı ve bekleme sınırlı)."""

    def __init__(self, client, mailto: str = "", store=None):
        self.c, self.mailto, self.store = client, mailto, store
        self.cache: dict[str, object] = {}

    def _get(self, url, params):
        key = url + json.dumps(params, sort_keys=True)
        if key not in self.cache:
            data = self.store.get(url, params) if self.store else None
            if data is None:
                data = self.c.get_json(url, {**params, "mailto": self.mailto})
                if self.store:
                    self.store.put(url, params, data)
            self.cache[key] = data
        return self.cache[key]

    def resolve(self, term: str) -> dict | None:
        res = self._get(KEYWORDS, {"search": term, "per-page": 5}).get("results", [])
        exact = [r for r in res if r.get("display_name", "").lower() == term.lower()]
        r = (exact or res or [None])[0]
        return {"id": r["id"].rsplit("/", 1)[-1], "name": r["display_name"], "n": r.get("works_count", 0)} if r else None

    def neighbors(self, kid: str, until_year: int | None = None) -> tuple[int, dict[str, dict]]:
        flt = f"keywords.id:keywords/{kid}" + (f",publication_year:<{until_year + 1}" if until_year else "")
        d = self._get(WORKS, {"filter": flt, "group_by": "keywords.id"})
        n = d.get("meta", {}).get("count", 0)
        out = {}
        for g in d.get("group_by", []):
            gid = str(g.get("key", "")).rsplit("/", 1)[-1]
            if gid and gid != kid:
                out[gid] = {"name": g.get("key_display_name", gid), "co": g.get("count", 0)}
        return n, out

    def count(self, filt: str) -> int:
        return self._get(WORKS, {"filter": filt, "per-page": 1, "select": "id"}).get("meta", {}).get("count", 0)

    def total(self) -> int:
        return self._get(WORKS, {"per-page": 1, "select": "id"}).get("meta", {}).get("count", 0)


STOP = {"of", "and", "the", "for", "in", "on", "with", "based", "systems", "system", "method", "methods"}


def artifact_risk(a: str, c: str) -> str | None:
    """Boşluğun etiketleme yapaylığı olma riski (sezgisel): kardeş kavram ya da özel isim."""
    ta = {w for w in a.lower().replace("-", " ").split() if w not in STOP and len(w) > 3}
    tc = {w for w in c.lower().replace("-", " ").split() if w not in STOP and len(w) > 3}
    if ta & tc:
        return f"ortak kök ({', '.join(sorted(ta & tc))}): kardeş/eş anlamlı kavram olabilir"
    if any(ch.isupper() for ch in c[1:]) or any(ch.isdigit() for ch in c):
        return "özel isim (araç/ürün/kıyaslama): farklı anahtar kelimeyle etiketlenmiş olabilir"
    return None


def mine(oa: OA, seed: str, m: int = 10, verify: int = 15, min_n_c: int = 50) -> dict:
    a = oa.resolve(seed)
    if not a:
        return {"seed": seed, "error": "kavram bulunamadı"}
    n_a, nb_a = oa.neighbors(a["id"])
    if not nb_a or not n_a:
        return {"seed": seed, "error": "komşu yok"}
    bs = sorted(nb_a, key=lambda b: -nb_a[b]["co"])[:m]
    walk: dict[str, dict] = {}
    for b in bs:
        n_b, nb_b = oa.neighbors(b)
        p_ba = nb_a[b]["co"] / n_a
        for c, v in nb_b.items():
            if c == a["id"] or c in nb_a or not n_b:
                continue
            e = walk.setdefault(c, {"name": v["name"], "score": 0.0, "via": []})
            e["score"] += p_ba * v["co"] / n_b
            e["via"].append(nb_a[b]["name"])
    top = sorted(walk, key=lambda c: -walk[c]["score"])[:verify]
    N = oa.total()
    gaps = []
    for c in top:
        info = oa.resolve(walk[c]["name"]) or {"n": 0}
        n_c = info.get("n", 0)
        if n_c < min_n_c:
            continue
        obs = oa.count(f"keywords.id:keywords/{a['id']},keywords.id:keywords/{c}")
        exp = n_a * n_c / N if N else 0.0
        pred = n_a * walk[c]["score"]
        gaps.append({"a": a["name"], "c": walk[c]["name"], "n_a": n_a, "n_c": n_c, "observed": obs,
                     "path_predicted": round(pred, 1), "gap_ratio": round((pred + 1) / (obs + 1), 2),
                     "expected": round(exp, 2), "surprise": round((exp + 1) / (obs + 1), 3),
                     "path_score": round(walk[c]["score"], 5), "via": walk[c]["via"][:5],
                     "artifact_risk": artifact_risk(a["name"], walk[c]["name"]),
                     "question": f"'{a['name']}' ile '{walk[c]['name']}' dünya literatüründe yalnız {obs} kez birlikte "
                                 f"anılmış; komşu kavramlar üzerinden yaklaşık {pred:.0f} beklenirdi. Ortak bağlantılar: "
                                 f"{', '.join(walk[c]['via'][:3])}. Bu bağlantı neden kurulmamış, kurulabilir mi?"})
    gaps.sort(key=lambda g: (g["artifact_risk"] is not None, -g["gap_ratio"]))
    return {"seed": seed, "a": a, "n_a": n_a, "b": [nb_a[b]["name"] for b in bs], "candidates": len(walk),
            "gaps": gaps}


def run(lab: Lab, client, seeds: list[str], m: int = 10, verify: int = 15, today: dt.date | None = None,
        use_store: bool = True) -> dict:
    from lab.store import Store
    today = today or dt.date.today()
    ttl = int((lab.config.get("discovery") or {}).get("store_ttl_days", 90))
    store = Store(lab.root, "openalex", ttl_days=ttl, today=today) if use_store else None
    oa = OA(client, lab.config["sources"]["openalex"].get("mailto", ""), store=store)
    out = {"date": today.isoformat(), "evidence_class": "E", "seeds": [], "errors": []}
    for s in seeds:
        try:
            out["seeds"].append(mine(oa, s, m=m, verify=verify))
        except Exception as e:  # bütçe ya da ağ: kalan tohumlar atlanır
            out["errors"].append({"seed": s, "error": f"{type(e).__name__}: {e}"[:200]})
            if "sınır" in str(e):
                break
    out["requests"] = getattr(client, "count", None)
    if store:
        out["store"] = {"hits": store.hits, "misses": store.misses, "bytes": store.size_bytes()}
    d = lab.root / GAPS_DIR
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{today.isoformat()}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n",
                                                 encoding="utf-8")
    return out
