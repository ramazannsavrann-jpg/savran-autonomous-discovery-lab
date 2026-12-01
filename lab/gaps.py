"""Küresel boşluk madenciliği — dünya literatüründe "olması beklenen ama olmayan" kavram bağlantıları.

Küçük örneklemle literatür tabanlı keşif (lab/lbd.py) bilineni yeniden bulur: örneklemde birlikte geçmeyen
çiftler dünyada çoğunlukla zaten bağlıdır (ölçüldü: 40/40, bkz. research/failed-attempts/ANALIZ-*-lbd-*.md).
Bu modül ağı doğrudan dünyadan kurar (OpenAlex, ~300 milyon eser; `group_by=keywords.id` ile bir kavramın
en sık birlikte geçtiği 200 kavram tek istekte gelir):

  1. A'nın küresel komşuları B (P(B|A) en yüksek m kavram)
  2. Her B'nin komşuları C;  C ∉ komşu(A)
  3. Yol puanı: Σ_B P(B|A)·P(C|B)  (iki adımlı rastgele yürüyüş olasılığı)
  4. En iyi adaylar için gerçek A–C birlikte geçme sayısı ve rastlantı beklentisi E = n(A)·n(C)/N
  6. Metin kontrolü (etiketleme yapaylığına karşı): ilk adaylar için başlık+özet birlikte geçme oranı, A'nın
     komşularının oranıyla karşılaştırılır; Poisson p < 0,01 ve oran ≥ 3 ise "metinde doğrulandı".
     (2026-12-01: Li-S ↔ asimetrik süperkapasitör ×102 etiket boşluğu metinde p ≈ 0,09 çıktı → çürütüldü.)
  5. Yol öngörüsü P = n(A)·yol puanı: A'yı inceleyen eserler komşularının davranışına göre C'yi kaç kez anmalıydı?
     Boşluk oranı = (P + 1) / (gözlenen + 1). Büyük oran = komşuları güçlüce bağlıyken A–C neredeyse hiç
     çalışılmamış. (Rastlantı beklentisi E konular kümelendiği için çok düşüktür; yalnız bilgi olarak verilir.)

Sonuçlar sınıf E (test edilmemiş hipotez). Maliyet: OpenAlex istek başına ~$0,0001; anahtarsız kullanımda
ücret çıkmaz (hesap/ödeme yöntemi yok); istek sayısı config ile sınırlı.
"""
from __future__ import annotations

import datetime as dt
import json
import math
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

    def text_count(self, *terms: str) -> int:
        """Başlık + özette (tam metin değil) birlikte geçen eser sayısı."""
        flt = ",".join(f'title_and_abstract.search:"{t}"' for t in terms)
        return self.count(flt)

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


def poisson_cdf(k: int, lam: float) -> float:
    """P(X ≤ k), X ~ Poisson(λ) — log uzayında, kütüphanesiz."""
    if lam <= 0:
        return 1.0
    total, term = 0.0, math.exp(-lam)
    for i in range(k + 1):
        if i:
            term *= lam / i
        total += term
    return min(1.0, total)


def head(term: str, words: int = 1) -> str:
    ws = term.lower().replace("-", " ").split()
    return " ".join(ws[-words:]) if len(ws) > words else ""


def siblings(a: str, names: dict[str, float], k: int = 3) -> list[str]:
    """A ile aynı baş isme sahip kavramlar (ör. '… batteries', '… solar cells'): adil karşılaştırma tabanı.
    Önce iki kelimelik, sonra tek kelimelik baş; komşuluk ağırlığına göre sıralı."""
    for w in (2, 1):
        h = head(a, w)
        if not h:
            continue
        al = a.lower().replace("-", " ")
        cand = [n for n in names if n.lower() != a.lower() and n.lower().replace("-", " ").endswith(" " + h)
                and al not in n.lower().replace("-", " ") and n.lower().replace("-", " ") not in al]  # alt/üst tür değil
        cand = sorted(cand, key=lambda n: -names[n])[:k]
        if cand:
            return cand
    return []


def text_check(oa: OA, a: str, c: str, via: list[str], sibs: list[str] | None = None, n_via: int = 3) -> dict:
    """Etiketleme yapaylığı kontrolü: A–C'nin başlık/özette birlikte geçme oranı tabanla karşılaştırılır.
    Taban: A'nın KARDEŞ kavramları (aynı baş isim) → adil; yoksa ara kavramlar B → iyimser, en fazla 'aday'.
    Beklenen = n_text(A) · ortalama P(C|taban); p = P(X ≤ gözlenen) (Poisson)."""
    n_a = oa.text_count(a)
    co_a = oa.text_count(a, c)
    basis = "kardeş kavramlar" if sibs else "ara kavramlar (iyimser)"
    rates, used = [], []
    for b in (sibs or via[:n_via]):
        n_b = oa.text_count(b)
        if n_b >= 20:
            rates.append(oa.text_count(b, c) / n_b)
            used.append(b)
    if not n_a or not rates:
        return {"verdict": "ölçülemedi", "n_text_a": n_a, "co_text": co_a, "basis": basis}
    base = sum(rates) / len(rates)
    exp = n_a * base
    p = poisson_cdf(co_a, exp)
    ratio = (exp + 1) / (co_a + 1)
    strong = p < 0.01 and ratio >= 3
    if strong and not sibs:
        verdict = "aday (yalnız ara-kavram tabanı)"
    else:
        verdict = ("metinde doğrulandı" if strong else
                   "zayıf (anlamlı değil)" if p < 0.1 else "yapaylık: metinde boşluk yok")
    return {"verdict": verdict, "basis": basis, "baseline_terms": used, "n_text_a": n_a, "co_text": co_a,
            "baseline_rate": round(base, 5),
            "rate_a": round(co_a / n_a, 5), "expected_text": round(exp, 1), "text_ratio": round(ratio, 2),
            "p_value": round(p, 4)}


def mine(oa: OA, seed: str, m: int = 10, verify: int = 15, min_n_c: int = 50, text_verify: int = 5) -> dict:
    a = oa.resolve(seed)
    if not a:
        return {"seed": seed, "error": "kavram bulunamadı"}
    n_a, nb_a = oa.neighbors(a["id"])
    if not nb_a or not n_a:
        return {"seed": seed, "error": "komşu yok"}
    bs = sorted(nb_a, key=lambda b: -nb_a[b]["co"])[:m]
    walk: dict[str, dict] = {}
    names: dict[str, float] = {v["name"]: v["co"] / n_a for v in nb_a.values()}
    for b in bs:
        n_b, nb_b = oa.neighbors(b)
        for v in nb_b.values():
            names[v["name"]] = names.get(v["name"], 0.0) + (v["co"] / n_b if n_b else 0.0)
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
    sibs = siblings(a["name"], names)
    for g in [x for x in gaps if not x["artifact_risk"]][:text_verify]:
        g["text_check"] = text_check(oa, g["a"], g["c"], g["via"], sibs=[x for x in sibs if x != g["c"]])
    order = {"metinde doğrulandı": 0, "aday (yalnız ara-kavram tabanı)": 1, "zayıf (anlamlı değil)": 2}
    gaps.sort(key=lambda g: (order.get((g.get("text_check") or {}).get("verdict"), 3), g["artifact_risk"] is not None,
                             -g["gap_ratio"]))
    return {"seed": seed, "a": a, "n_a": n_a, "b": [nb_a[b]["name"] for b in bs], "siblings": sibs,
            "candidates": len(walk),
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
