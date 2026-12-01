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


# --- Geriye dönük test (HANDOFF C): kesim yılına kadarki veriyle boşluk bul, sonra kapanıp kapanmadığını ölç -------
def fisher_greater(a: int, b: int, c: int, d: int) -> float:
    """Tek yönlü Fisher kesin testi: [[a, b], [c, d]] tablosunda a'nın bu kadar büyük olma olasılığı."""
    n1, n2, k = a + b, c + d, a + c
    tot = math.comb(n1 + n2, k)
    return min(1.0, sum(math.comb(n1, i) * math.comb(n2, k - i) for i in range(a, min(n1, k) + 1)) / tot) if tot else 1.0


def backtest_seed(oa: OA, seed: str, cutoff: int = 2018, post_end: int = 2025, m: int = 10, pool: int = 40,
                  k: int = 8, rng_seed: int = 0) -> dict:
    """Kesim yılına (dahil) kadarki ağla aday C'leri puanla; dört grubu (boşluk oranı, yol puanı, rastgele,
    popülerlik) aynı ölçütle karşılaştır: kesimden SONRAKİ yıllarda A–C birlikte geçme oranı, kesim öncesi
    öngörülen orana ulaştı mı ("kapandı")? Ayrıca kendi geçmiş hızına göre ivmelenme (≥3×) ölçülür.
    Sızıntı önlemi: aday seçimi ve puanlar yalnız publication_year ≤ cutoff verisiyle yapılır."""
    import random
    a = oa.resolve(seed)
    if not a:
        return {"seed": seed, "error": "kavram bulunamadı"}
    pre_f, post_f = f"publication_year:<{cutoff + 1}", f"publication_year:{cutoff + 1}-{post_end}"
    n_a, nb_a = oa.neighbors(a["id"], until_year=cutoff)
    if not n_a or not nb_a:
        return {"seed": seed, "error": "kesim öncesi komşu yok"}
    n_a_post = oa.count(f"keywords.id:keywords/{a['id']},{post_f}")
    bs = sorted(nb_a, key=lambda b: -nb_a[b]["co"])[:m]
    walk: dict[str, dict] = {}
    for b in bs:
        n_b, nb_b = oa.neighbors(b, until_year=cutoff)
        if not n_b:
            continue
        p_ba = nb_a[b]["co"] / n_a
        for c, v in nb_b.items():
            if c == a["id"] or c in nb_a:
                continue
            e = walk.setdefault(c, {"name": v["name"], "score": 0.0, "pop": 0})
            e["score"] += p_ba * v["co"] / n_b
            e["pop"] += v["co"]
    cand = sorted(walk, key=lambda c: -walk[c]["score"])[:pool]
    for c in cand:
        e = walk[c]
        e["pre"] = oa.count(f"keywords.id:keywords/{a['id']},keywords.id:keywords/{c},{pre_f}")
        e["pred"] = n_a * e["score"]
        e["gap_ratio"] = (e["pred"] + 1) / (e["pre"] + 1)
    # Kalibrasyon (yalnız kesim öncesi veriyle): yol öngörüsü gerçek oranları sistematik abartır (ölçüldü ~30×).
    ratios = sorted((walk[c]["pre"] / n_a) / walk[c]["score"] for c in cand if walk[c]["score"] > 0)
    kappa = ratios[len(ratios) // 2] if ratios else 1.0
    rnd = random.Random(f"{seed}:{cutoff}:{rng_seed}")
    groups = {
        "gap": sorted(cand, key=lambda c: -walk[c]["gap_ratio"])[:k],
        "path": cand[:k],
        "random": rnd.sample(cand, min(k, len(cand))),
        "popular": sorted(cand, key=lambda c: -walk[c]["pop"])[:k],
    }
    # Eşleştirilmiş taban: her boşluk çiftine kesim öncesi sayısı (pre) en yakın, boşluk grubunda olmayan aday
    # (düşük başlangıç sayısının "ortalamaya dönüş" büyümesini ayırmak için)
    rest = [c for c in cand if c not in groups["gap"]]
    rnd.shuffle(rest)
    matched = []
    for c in groups["gap"]:
        if not rest:
            break
        best = min(rest, key=lambda x: abs(math.log(walk[x]["pre"] + 1) - math.log(walk[c]["pre"] + 1)))
        matched.append(best)
        rest.remove(best)
    groups["matched"] = matched
    rows = {}
    for c in {c for g in groups.values() for c in g}:
        e = walk[c]
        post = oa.count(f"keywords.id:keywords/{a['id']},keywords.id:keywords/{c},{post_f}")
        pred_rate = e["score"] * kappa                  # kalibre öngörülen birlikte anılma oranı (A eseri başına)
        post_rate = post / n_a_post if n_a_post else 0.0
        own_rate = e["pre"] / n_a                       # kendi geçmiş hızı
        log_growth = math.log((post + 1) / max(n_a_post, 1)) - math.log((e["pre"] + 1) / n_a)
        rows[c] = {"c": e["name"], "pre": e["pre"], "post": post, "pred_pre": round(e["pred"], 1),
                   "gap_ratio": round(e["gap_ratio"], 2), "path_score": round(e["score"], 5), "pop": e["pop"],
                   "post_rate": round(post_rate, 6), "pred_rate": round(pred_rate, 6),
                   "log_growth": round(log_growth, 4),
                   "closed": bool(post_rate >= 0.5 * pred_rate and post >= 5 and pred_rate > own_rate),
                   "accelerated": bool(post >= 5 and log_growth >= math.log(2))}
    return {"seed": seed, "a": a, "cutoff": cutoff, "post_end": post_end, "n_a_pre": n_a, "n_a_post": n_a_post,
            "kappa": round(kappa, 5),
            "pool": len(cand), "groups": {g: [rows[c] for c in ids] for g, ids in groups.items()}}


def perm_test_mean(x: list[float], y: list[float], n: int = 5000, seed: int = 0) -> float:
    """Tek yönlü permütasyon testi: ort(x) − ort(y) bu kadar büyük mü? (kütüphanesiz)"""
    import random
    if not x or not y:
        return 1.0
    obs = sum(x) / len(x) - sum(y) / len(y)
    allv, nx, r, hit = x + y, len(x), random.Random(seed), 0
    for _ in range(n):
        r.shuffle(allv)
        if sum(allv[:nx]) / nx - sum(allv[nx:]) / (len(allv) - nx) >= obs - 1e-12:
            hit += 1
    return (hit + 1) / (n + 1)


MIN_PRE_WORKS = 500  # kesimde bu kadar eseri olmayan "genç" kavram adil test edilemez (κ ≈ 0; ör. LLM 2018'de yok)


def eligible(seed_result: dict) -> bool:
    return ("groups" in seed_result and seed_result.get("n_a_pre", 0) >= MIN_PRE_WORKS
            and seed_result.get("kappa", 0) > 0)


def summarize_backtest(results: list[dict]) -> dict:
    out = {"_excluded": sorted(s["seed"] for s in results if "groups" in s and not eligible(s))}
    results = [s for s in results if eligible(s)]
    for g in ("gap", "path", "random", "popular", "matched"):
        rows = [r for s in results if "groups" in s for r in s["groups"].get(g, [])]
        n = len(rows)
        closed = sum(r["closed"] for r in rows)
        acc = sum(r["accelerated"] for r in rows)
        out[g] = {"pairs": n, "closed": closed, "closed_rate": round(closed / n, 3) if n else None,
                  "accelerated": acc, "accelerated_rate": round(acc / n, 3) if n else None,
                  "median_post": sorted(r["post"] for r in rows)[n // 2] if n else None,
                  "mean_log_growth": round(sum(r.get("log_growth", 0) for r in rows) / n, 4) if n else None}
    rand = [r.get("log_growth", 0) for s in results if "groups" in s for r in s["groups"].get("random", [])]
    matched = [r.get("log_growth", 0) for s in results if "groups" in s for r in s["groups"].get("matched", [])]
    for g in ("gap", "path", "popular"):
        a, b = out[g]["closed"], out[g]["pairs"] - out[g]["closed"]
        c, d = out["random"]["closed"], out["random"]["pairs"] - out["random"]["closed"]
        out[g]["p_vs_random_closed"] = round(fisher_greater(a, b, c, d), 4) if out[g]["pairs"] else None
        a, b = out[g]["accelerated"], out[g]["pairs"] - out[g]["accelerated"]
        c, d = out["random"]["accelerated"], out["random"]["pairs"] - out["random"]["accelerated"]
        out[g]["p_vs_random_accelerated"] = round(fisher_greater(a, b, c, d), 4) if out[g]["pairs"] else None
        xs = [r.get("log_growth", 0) for s in results if "groups" in s for r in s["groups"].get(g, [])]
        out[g]["p_vs_random_growth"] = round(perm_test_mean(xs, rand), 4) if xs else None
    gx = [r.get("log_growth", 0) for s in results if "groups" in s for r in s["groups"].get("gap", [])]
    if out.get("matched", {}).get("pairs"):
        out["gap"]["p_vs_matched_growth"] = round(perm_test_mean(gx, matched), 4)
    return out


def run_backtest(lab: Lab, client, seeds: list[str], cutoff: int = 2018, post_end: int = 2025,
                 today: dt.date | None = None, **kw) -> dict:
    from lab.store import Store
    today = today or dt.date.today()
    ttl = int((lab.config.get("discovery") or {}).get("store_ttl_days", 90))
    oa = OA(client, lab.config["sources"]["openalex"].get("mailto", ""),
            store=Store(lab.root, "openalex", ttl_days=ttl, today=today))
    res, errors = [], []
    for s in seeds:
        try:
            res.append(backtest_seed(oa, s, cutoff=cutoff, post_end=post_end, **kw))
        except Exception as e:  # bütçe ya da ağ
            errors.append({"seed": s, "error": f"{type(e).__name__}: {e}"[:200]})
            if "sınır" in str(e):
                break
    out = {"date": today.isoformat(), "cutoff": cutoff, "post_end": post_end, "evidence_class": "B",
           "method": "kesim ≤ yıl verisiyle aday seçimi; öngörü havuz ortancasıyla kalibre (κ, yalnız kesim öncesi); "
                     "kapanma = sonraki oran ≥ 0,5 × kalibre öngörü, ≥ 5 eser ve öngörü geçmiş hızdan büyük; "
                     "ivmelenme = ≥ 5 eser ve A'ya göre payı ≥ 2×; büyüme = ln(sonraki pay / önceki pay); "
                     "taban: aynı havuzdan rastgele; testler: Fisher (oran), permütasyon (ortalama büyüme)",
           "seeds": res, "errors": errors, "summary": summarize_backtest(res),
           "requests": getattr(client, "count", None)}
    # Birikimli: aynı kesim için önceki tohumlarla birleştirilmiş özet (tohumlar haftalık döner)
    d = lab.root / GAPS_DIR
    d.mkdir(parents=True, exist_ok=True)
    allp = d / f"backtest-{cutoff}-all.json"
    prev = json.loads(allp.read_text(encoding="utf-8")) if allp.exists() else {"seeds": []}
    merged = {s["seed"]: s for s in prev.get("seeds", []) if "groups" in s}
    merged.update({s["seed"]: s for s in res if "groups" in s})
    cum = {"cutoff": cutoff, "post_end": post_end, "updated": today.isoformat(), "evidence_class": "B",
           "method": out["method"], "seeds": list(merged.values()), "summary": summarize_backtest(list(merged.values()))}
    allp.write_text(json.dumps(cum, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (d / f"backtest-{cutoff}-{today.isoformat()}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n",
                                                                    encoding="utf-8")
    out["cumulative"] = cum["summary"]
    out["cumulative_seeds"] = len(merged)
    return out
