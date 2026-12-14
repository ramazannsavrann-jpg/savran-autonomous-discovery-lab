"""H-C1 — metin düzeyi boşluğun geriye dönük testi (kesim ≤ 2018, ölçüm 2019–2025).

Soru: 2026-12-01'de etiket boşluğunun (keywords.id) büyük ölçüde OpenAlex etiketleme yapaylığı olduğu görüldü ve
`gaps.text_check` eklendi: A–C'nin başlık+özette birlikte geçme oranı, A'nın KARDEŞ kavramlarının (aynı baş isim,
ör. '… batteries') C ile birlikte geçme oranıyla karşılaştırılır. Bu "kardeş tabanlı metin boşluğu" geleceği
(boşluğun kapanmasını / A–C'nin hızlı büyümesini) öngörüyor mu?

Yöntem (sızıntısız; adaylar ve ölçütler yalnız publication_year ≤ kesim verisiyle):
  1. Aday havuzu: gaps.backtest_seed ile aynı iki adımlı yürüyüş (kesim öncesi etiket ağı), yol puanına göre ilk `pool`.
  2. Kardeşler: kesim öncesi komşu adlarından gaps.siblings (A ile aynı baş isim); en büyük n_sib tanesi (metin),
     Σn(S) ≥ MIN_SIB_TEXT değilse tohum dışlanır (küçük taban = gürültü; ilk denemede Mg–S 44 eser → oranlar 0).
  3. Her C için (başlık+özet, kesim öncesi): co(A,C), co(S,C) → beklenen = n(A)·Σ_S co(S,C)/Σ_S n(S) (havuzlu),
     metin oranı = (beklenen+1)/(co+1), Poisson p.
  4. Gruplar: `gap` = beklenen ≥ 3 olanlardan metin oranı en büyük k; `matched` = her gap çiftine kesim öncesi
     co(A,C) sayısı en yakın, metin oranı < 1,5 olan aday (aynı başlangıç sayısı, ama kardeşlere göre eksik değil:
     ortalamaya dönüş etkisini ayırır); `random` = havuzdan rastgele k.
  5. Sonuç: ln büyüme = ln((co_post+1)/n_post(A)) − ln((co_pre+1)/n_pre(A)) (A'nın payı içinde A–C payının değişimi).

Önceden kayıtlı ölçüt (research/hypotheses/future-technologies/H-future-technologies-002-*.yaml):
  birincil = tohum düzeyinde işaret-çevirme permütasyon testi, ort(gap − matched) ln büyüme > 0, p < 0,01
  → ancak o zaman metin boşlukları "öngörü" diye sunulabilir. Aksi halde araştırma sorusu (E) olarak kalırlar.

Maliyet: başlık+özet araması OpenAlex'te "arama" sayılır (1.000 istekte $1). Tohum başına ≈ 2 + 4 + pool·(2 + n_sib)
istek (pool 16, 2 kardeş ≈ 70). Ücretsiz anahtarın günlük hakkı $1; anahtarsız $0,10; ödeme yöntemi yok → ücret çıkamaz.
"""
from __future__ import annotations

import datetime as dt
import json
import math
import random

from lab.config import Lab
from lab.gaps import GAPS_DIR, OA, poisson_cdf, siblings

MIN_PRE_TEXT = 300   # kesimde başlık+özette bu kadar eseri olmayan tohum adil test edilemez
MIN_SIB_TEXT = 1000  # kardeş tabanı (Σ başlık+özet eseri) bundan küçükse oran gürültülü: tohum dışlanır


def text_n(oa: OA, terms: tuple[str, ...], years: str) -> int:
    flt = ",".join(f'title_and_abstract.search:"{t}"' for t in terms) + f",publication_year:{years}"
    return oa.count(flt)


def walk_pre(oa: OA, a: dict, cutoff: int, m: int) -> tuple[int, dict, dict[str, float]]:
    """Kesim öncesi etiket ağında iki adımlı yürüyüş (gaps.backtest_seed ile aynı istekler → depodan gelir)."""
    n_a, nb_a = oa.neighbors(a["id"], until_year=cutoff)
    names = {v["name"]: v["co"] / n_a for v in nb_a.values()} if n_a else {}
    walk: dict[str, dict] = {}
    for b in sorted(nb_a, key=lambda b: -nb_a[b]["co"])[:m]:
        n_b, nb_b = oa.neighbors(b, until_year=cutoff)
        if not n_b:
            continue
        p_ba = nb_a[b]["co"] / n_a
        for c, v in nb_b.items():
            names[v["name"]] = names.get(v["name"], 0.0) + v["co"] / n_b
            if c == a["id"] or c in nb_a:
                continue
            e = walk.setdefault(c, {"name": v["name"], "score": 0.0})
            e["score"] += p_ba * v["co"] / n_b
    return n_a, walk, names


def backtest_text_seed(oa: OA, seed: str, cutoff: int = 2018, post_end: int = 2025, m: int = 10, pool: int = 16,
                       k: int = 5, n_sib: int = 2, rng_seed: int = 0) -> dict:
    a = oa.resolve(seed)
    if not a:
        return {"seed": seed, "error": "kavram bulunamadı"}
    pre, post = f"<{cutoff + 1}", f"{cutoff + 1}-{post_end}"
    n_lab, walk, names = walk_pre(oa, a, cutoff, m)
    if not walk:
        return {"seed": seed, "error": "kesim öncesi komşu yok"}
    sibs = siblings(a["name"], names, k=n_sib + 2)
    cand = sorted(walk, key=lambda c: -walk[c]["score"])
    cand = [c for c in cand if walk[c]["name"] not in sibs][:pool]
    na_pre, na_post = text_n(oa, (a["name"],), pre), text_n(oa, (a["name"],), post)
    # Kardeşler metin büyüklüğüne göre seçilir (küçük kardeş = gürültülü taban); oran havuzlanır (Σco / Σn)
    sizes = {s: text_n(oa, (s,), pre) for s in sibs}
    sib_n = dict(sorted(((s, n) for s, n in sizes.items() if n >= 20), key=lambda x: -x[1])[:n_sib])
    base = {"seed": seed, "a": a, "cutoff": cutoff, "post_end": post_end, "n_text_pre": na_pre,
            "n_text_post": na_post, "siblings": sib_n}
    if sum(sib_n.values()) < MIN_SIB_TEXT:
        return {**base, "error": f"kardeş tabanı küçük (Σn = {sum(sib_n.values())} < {MIN_SIB_TEXT})"}
    if na_pre < MIN_PRE_TEXT or not na_post:
        return {**base, "error": f"kesimde metin eseri az ({na_pre} < {MIN_PRE_TEXT})"}
    rows = {}
    for c in cand:
        cn = walk[c]["name"]
        co_pre, co_post = text_n(oa, (a["name"], cn), pre), text_n(oa, (a["name"], cn), post)
        rate = sum(text_n(oa, (s, cn), pre) for s in sib_n) / sum(sib_n.values())
        exp = na_pre * rate
        rows[c] = {"c": cn, "path_score": round(walk[c]["score"], 5), "co_pre": co_pre, "co_post": co_post,
                   "sib_rate": round(rate, 6), "expected_pre": round(exp, 2),
                   "text_ratio": round((exp + 1) / (co_pre + 1), 3), "p_pre": round(poisson_cdf(co_pre, exp), 5),
                   "log_growth": round(math.log((co_post + 1) / na_post) - math.log((co_pre + 1) / na_pre), 4)}
    ids = list(rows)
    gap = sorted([c for c in ids if rows[c]["expected_pre"] >= 3], key=lambda c: -rows[c]["text_ratio"])[:k]
    gap = [c for c in gap if rows[c]["text_ratio"] > 1.5]
    rest = [c for c in ids if c not in gap and rows[c]["text_ratio"] < 1.5]
    rnd = random.Random(f"{seed}:{cutoff}:{rng_seed}")
    rnd.shuffle(rest)
    matched = []
    for c in gap:
        if not rest:
            break
        best = min(rest, key=lambda x: abs(math.log(rows[x]["co_pre"] + 1) - math.log(rows[c]["co_pre"] + 1)))
        matched.append(best)
        rest.remove(best)
    groups = {"gap": gap, "matched": matched, "random": rnd.sample(ids, min(k, len(ids)))}
    return {**base, "pool": len(ids), "rows": list(rows.values()),
            "groups": {g: [rows[c]["c"] for c in v] for g, v in groups.items()}}


def signflip(diffs: list[float], n: int = 20000, seed: int = 0) -> float:
    """Tek yönlü işaret-çevirme permütasyon testi: ort(diffs) > 0 mı? (küçük n'de tam sayım)"""
    if not diffs:
        return 1.0
    obs = sum(diffs) / len(diffs)
    if len(diffs) <= 16:
        tot = hit = 0
        for mask in range(1 << len(diffs)):
            s = sum(-d if mask >> i & 1 else d for i, d in enumerate(diffs)) / len(diffs)
            tot += 1
            hit += s >= obs - 1e-12
        return hit / tot
    r, hit = random.Random(seed), 0
    for _ in range(n):
        if sum(d if r.random() < 0.5 else -d for d in diffs) / len(diffs) >= obs - 1e-12:
            hit += 1
    return (hit + 1) / (n + 1)


def summarize(results: list[dict]) -> dict:
    ok = [s for s in results if "groups" in s and s["groups"]["gap"] and s["groups"]["matched"]]
    out = {"seeds_used": len(ok), "_excluded": sorted(f"{s['seed']}: {s.get('error', 'boşluk çifti yok')}"
                                                       for s in results if s not in ok)}

    def lg(s, g):
        by = {r["c"]: r for r in s["rows"]}
        return [by[c]["log_growth"] for c in s["groups"][g]]

    for g in ("gap", "matched", "random"):
        xs = [x for s in ok for x in lg(s, g)]
        out[g] = {"pairs": len(xs), "mean_log_growth": round(sum(xs) / len(xs), 4) if xs else None}
    seed_d = [sum(lg(s, "gap")) / len(lg(s, "gap")) - sum(lg(s, "matched")) / len(lg(s, "matched")) for s in ok]
    pair_d = [g - m for s in ok for g, m in zip(lg(s, "gap"), lg(s, "matched"))]
    rnd_d = [sum(lg(s, "gap")) / len(lg(s, "gap")) - sum(lg(s, "random")) / len(lg(s, "random")) for s in ok]
    out["primary"] = {"test": "tohum düzeyi işaret-çevirme, ort(gap − matched) ln büyüme > 0",
                      "n_seeds": len(seed_d), "mean_diff": round(sum(seed_d) / len(seed_d), 4) if seed_d else None,
                      "p": round(signflip(seed_d), 4), "threshold": 0.01}
    out["secondary"] = {"pair_level_vs_matched": {"n": len(pair_d), "p": round(signflip(pair_d), 4)},
                        "seed_level_vs_random": {"n": len(rnd_d), "p": round(signflip(rnd_d), 4),
                                                 "mean_diff": round(sum(rnd_d) / len(rnd_d), 4) if rnd_d else None}}
    # Tüm havuzda: metin oranı ile büyüme arasında Spearman (aynı tohum içinde sıralama), bilgi amaçlı
    rhos = []
    for s in ok:
        rs = s["rows"]
        if len(rs) >= 5:
            rhos.append(spearman([r["text_ratio"] for r in rs], [r["log_growth"] for r in rs]))
    out["spearman_mean"] = round(sum(rhos) / len(rhos), 3) if rhos else None
    p, md = out["primary"]["p"], out["primary"]["mean_diff"]
    if len(seed_d) < 8:
        out["verdict"] = f"yetersiz veri ({len(seed_d)} tohum < 8): karar verilmez"
    elif p < 0.01 and md > 0:
        out["verdict"] = "öngörü gücü var (p < 0,01): metin boşlukları büyümeyi eşleştirilmiş tabandan iyi öngörüyor (B)"
    elif p < 0.1 and md > 0:
        out["verdict"] = "zayıf sinyal (0,01 ≤ p < 0,1): öngörü denmez (B)"
    else:
        out["verdict"] = "öngörü gücü yok: metin boşlukları eşleştirilmiş tabandan hızlı büyümüyor (B, olumsuz)"
    return out


def spearman(x: list[float], y: list[float]) -> float:
    def rank(v):
        o = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        i = 0
        while i < len(o):
            j = i
            while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]:
                j += 1
            for t in range(i, j + 1):
                r[o[t]] = (i + j) / 2
            i = j + 1
        return r
    rx, ry = rank(x), rank(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    sxy = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    sx = math.sqrt(sum((a - mx) ** 2 for a in rx))
    sy = math.sqrt(sum((b - my) ** 2 for b in ry))
    return sxy / (sx * sy) if sx and sy else 0.0


def run(lab: Lab, client, seeds: list[str], cutoff: int = 2018, post_end: int = 2025,
        today: dt.date | None = None, **kw) -> dict:
    """Tohumları çalıştırır, birikimli dosyaya ekler (research/gaps/textbacktest-<kesim>-all.json)."""
    from lab.store import Store
    today = today or dt.date.today()
    ttl = int((lab.config.get("discovery") or {}).get("store_ttl_days", 90))
    oa = OA(client, lab.config["sources"]["openalex"].get("mailto", ""),
            store=Store(lab.root, "openalex", ttl_days=ttl, today=today))
    d = lab.root / GAPS_DIR
    d.mkdir(parents=True, exist_ok=True)
    allp = d / f"textbacktest-{cutoff}-all.json"
    prev = json.loads(allp.read_text(encoding="utf-8")) if allp.exists() else {"seeds": []}
    merged = {s["seed"]: s for s in prev.get("seeds", [])}
    errors = []
    for s in seeds:
        try:
            merged[s] = backtest_text_seed(oa, s, cutoff=cutoff, post_end=post_end, **kw)
        except Exception as e:  # bütçe (429/istek sınırı) ya da ağ: kalan tohumlar sonraki çalıştırmaya
            errors.append({"seed": s, "error": f"{type(e).__name__}: {e}"[:200]})
            if "sınır" in str(e) or "429" in str(e):
                break
    cum = {"hypothesis": "H-future-technologies-002", "cutoff": cutoff, "post_end": post_end,
           "updated": today.isoformat(), "evidence_class": "B", "method": __doc__.split("Maliyet:")[0].strip(),
           "seeds": list(merged.values()), "summary": summarize(list(merged.values()))}
    allp.write_text(json.dumps(cum, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return {"summary": cum["summary"], "errors": errors, "requests": getattr(client, "count", None),
            "done": sorted(merged)}


def pending(lab: Lab, seeds: list[str], cutoff: int = 2018) -> list[str]:
    """Birikimli dosyada henüz başarıyla işlenmemiş tohumlar (sırayı korur)."""
    p = lab.root / GAPS_DIR / f"textbacktest-{cutoff}-all.json"
    done = set()
    if p.exists():
        done = {s["seed"] for s in json.loads(p.read_text(encoding="utf-8")).get("seeds", [])}
    return [s for s in seeds if s not in done]
