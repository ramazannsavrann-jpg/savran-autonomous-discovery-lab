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


def select_groups(rows: list[dict], seed: str, cutoff: int = 2018, k: int = 5, rng_seed: int = 0) -> dict:
    """backtest_text_seed'deki gap/matched seçiminin aynısı, yalnız kayıtlı satırlarla (ağsız; sıfır modeli için).
    Kayıtlı veriyle saklanan grupları birebir üretmesi testle denetlenir."""
    by = {r["c"]: r for r in rows}
    ids = list(by)
    gap = sorted([c for c in ids if by[c]["expected_pre"] >= 3], key=lambda c: -by[c]["text_ratio"])[:k]
    gap = [c for c in gap if by[c]["text_ratio"] > 1.5]
    rest = [c for c in ids if c not in gap and by[c]["text_ratio"] < 1.5]
    rnd = random.Random(f"{seed}:{cutoff}:{rng_seed}")
    rnd.shuffle(rest)
    matched = []
    for c in gap:
        if not rest:
            break
        best = min(rest, key=lambda x: abs(math.log(by[x]["co_pre"] + 1) - math.log(by[c]["co_pre"] + 1)))
        matched.append(best)
        rest.remove(best)
    return {"gap": gap, "matched": matched}


def _poisson(r: random.Random, lam: float) -> int:
    """Poisson örneklemi (λ < 30: Knuth, tam; λ ≥ 30: normal yaklaşım, yuvarlanmış — sıfır modeli için yeterli)."""
    if lam <= 0:
        return 0
    if lam < 30:
        lim, k, p = math.exp(-lam), 0, 1.0
        while True:
            p *= r.random()
            if p <= lim:
                return k
            k += 1
    return max(0, int(round(r.gauss(lam, math.sqrt(lam)))))


def _seed_diff(s: dict, rows: list[dict]) -> float | None:
    g = select_groups(rows, s["seed"], s.get("cutoff", 2018))
    if not g["gap"] or not g["matched"]:
        return None
    by = {r["c"]: r["log_growth"] for r in rows}
    return (sum(by[c] for c in g["gap"]) / len(g["gap"])
            - sum(by[c] for c in g["matched"]) / len(g["matched"]))


def selection_null(results: list[dict], sims: int = 2000, seed: int = 0, trend_sd: float = 0.0) -> dict:
    """Parametrik sıfır modeli: "çifte özgü gerçek değişim yok" (H0) altında birincil istatistiğin dağılımı.

    Her satır için H0 oranı havuzlanır: r = (co_pre + co_post) / (n_pre + n_post). co_pre*, co_post* ~ Poisson(r·n),
    beklenen (kardeş tabanı) sabit tutulur; metin oranı, gap/matched seçimi ve ln büyüme AYNI kurallarla yeniden
    hesaplanır. Böylece yalnız sayım gürültüsü + seçim kuralının (ortalamaya dönüş) ürettiği fark ölçülür.
    Gözlenen fark bu dağılımın içindeyse sinyal seçim yapaylığıyla açıklanabilir.
    trend_sd > 0: her çifte boşluktan bağımsız rastgele eğilim (λ_post·e^ε, ε ~ N(0, trend_sd²)) eklenir; gerçek
    verideki aşırı dağılımı taklit eder (calibrate_trend_sd). Saf Poisson (0) p'yi olduğundan küçük gösterebilir."""
    ok = [s for s in results if "groups" in s and s["groups"]["gap"] and s["groups"]["matched"]]
    obs_d = [d for s in ok if (d := _seed_diff(s, s["rows"])) is not None]
    if not obs_d:
        return {"error": "kullanılabilir tohum yok"}
    obs = sum(obs_d) / len(obs_d)
    r = random.Random(seed)
    null, used = [], []
    for _ in range(sims):
        ds = []
        for s in ok:
            npre, npost = s["n_text_pre"], s["n_text_post"]
            rows = []
            for x in s["rows"]:
                rate = (x["co_pre"] + x["co_post"]) / (npre + npost)
                eps = r.gauss(0.0, trend_sd) if trend_sd else 0.0
                cp, cq = _poisson(r, rate * npre), _poisson(r, rate * npost * math.exp(eps))
                rows.append({"c": x["c"], "co_pre": cp, "expected_pre": x["expected_pre"],
                             "text_ratio": (x["expected_pre"] + 1) / (cp + 1),
                             "log_growth": math.log((cq + 1) / npost) - math.log((cp + 1) / npre)})
            d = _seed_diff(s, rows)
            if d is not None:
                ds.append(d)
        if ds:
            null.append(sum(ds) / len(ds))
            used.append(len(ds))
    null.sort()
    q = lambda f: round(null[min(len(null) - 1, int(f * len(null)))], 4)  # noqa: E731
    return {"model": "H0: boşluğa bağlı değişim yok; Poisson sayım gürültüsü + aynı seçim kuralı"
                     + (f" + çift eğilimi N(0, {trend_sd:g}²)" if trend_sd else ""), "trend_sd": trend_sd,
            "sims": len(null), "observed": round(obs, 4), "n_seeds": len(obs_d),
            "null_mean": round(sum(null) / len(null), 4), "null_q05": q(0.05), "null_q50": q(0.5),
            "null_q95": q(0.95), "mean_seeds_per_sim": round(sum(used) / len(used), 2),
            "p_null": round((1 + sum(x >= obs - 1e-12 for x in null)) / (1 + len(null)), 4),
            "excess_over_null": round(obs - sum(null) / len(null), 4)}


def _row_var(results: list[dict], trend_sd: float | None, r: random.Random) -> float:
    """Tohum içi ortalamadan arındırılmış ln büyümenin havuzlu varyansı (None = gözlenen veri)."""
    dev = []
    for s in results:
        npre, npost = s["n_text_pre"], s["n_text_post"]
        if trend_sd is None:
            xs = [x["log_growth"] for x in s["rows"]]
        else:
            xs = []
            for x in s["rows"]:
                rate = (x["co_pre"] + x["co_post"]) / (npre + npost)
                cp = _poisson(r, rate * npre)
                cq = _poisson(r, rate * npost * math.exp(r.gauss(0.0, trend_sd) if trend_sd else 0.0))
                xs.append(math.log((cq + 1) / npost) - math.log((cp + 1) / npre))
        m = sum(xs) / len(xs)
        dev += [(v - m) ** 2 for v in xs]
    return sum(dev) / len(dev)


def calibrate_trend_sd(results: list[dict], reps: int = 40, seed: int = 0) -> dict:
    """Sıfır modelindeki satır varyansı gözlenen satır varyansına eşit olacak trend_sd (ikiye bölme).
    Bütün satırlar kullanılır (yalnız gap/matched değil), böylece kalibrasyon boşluk etkisini içermez sayılır."""
    ok = [s for s in results if "rows" in s and len(s["rows"]) >= 5]
    target = _row_var(ok, None, random.Random(seed))
    sim = lambda t: sum(_row_var(ok, t, random.Random(seed + i)) for i in range(reps)) / reps  # noqa: E731
    v0 = sim(0.0)
    if v0 >= target:
        return {"observed_var": round(target, 4), "poisson_var": round(v0, 4), "trend_sd": 0.0}
    lo, hi = 0.0, 3.0
    for _ in range(20):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if sim(mid) < target else (lo, mid)
    return {"observed_var": round(target, 4), "poisson_var": round(v0, 4), "trend_sd": round((lo + hi) / 2, 3)}


def null_report(lab: Lab, cutoff: int = 2018, sims: int = 2000, seed: int = 0) -> dict:
    """Kayıtlı sonuç dosyasından iki sıfır modeli (saf Poisson + kalibre aşırı dağılım); sonucu yan dosyaya yazar.
    ÖNCEDEN KAYITLI DEĞİL (2026-12-28, birincil sonuç görüldükten sonra eklendi): yalnız açıklayıcı/ikincil."""
    p = lab.root / GAPS_DIR / f"textbacktest-{cutoff}-all.json"
    if not p.exists():
        return {"error": f"sonuç dosyası yok: {p.name}"}
    res = json.loads(p.read_text(encoding="utf-8")).get("seeds", [])
    ok = [s for s in res if "groups" in s and s["groups"]["gap"] and s["groups"]["matched"]]
    if not ok:
        return {"error": "kullanılabilir tohum yok"}
    cal = calibrate_trend_sd(ok, seed=seed)
    out = {"hypothesis": "H-future-technologies-002", "cutoff": cutoff, "preregistered": False,
           "note": "Birincil sonuç görüldükten sonra eklenen açıklayıcı analiz; karar önceden kayıtlı ölçüte göre verilir.",
           "calibration": cal, "poisson": selection_null(ok, sims=sims, seed=seed),
           "calibrated": selection_null(ok, sims=sims, seed=seed, trend_sd=cal["trend_sd"])}
    c = out["calibrated"]
    out["verdict"] = (f"seçim + gürültü ortalama {c['null_mean']} fark üretiyor (gözlenen {c['observed']}); kalibre "
                      f"sıfır modelinde p = {c['p_null']} " + ("< 0,01" if c["p_null"] < 0.01 else "≥ 0,01 → öngörü denmez"))
    (lab.root / GAPS_DIR / f"textbacktest-{cutoff}-null.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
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
