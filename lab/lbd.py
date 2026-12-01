"""Literatür tabanlı keşif (Swanson ABC modeli) — alandan bağımsız hipotez üretimi.

Fikir: A–B ve B–C kavramları literatürde birlikte anılıyor ama A–C hiç birlikte anılmıyorsa, A ile C
arasında henüz kurulmamış bir bağlantı olabilir (Swanson 1986: balık yağı – Raynaud). Kavramlar OpenAlex'in
eserlere atadığı anahtar kelimelerdir (dil modeli gerekmez).

Yöntemin gücü UYDURULMAZ, ölçülür: geriye dönük test — `cutoff` yılına kadarki eserlerle tahmin yapılır,
sonraki yıllarda bu çiftlerin gerçekten birlikte anılma oranı (precision@K) iki tabanla karşılaştırılır:
rastgele aday çift ve popülerlik (df_A · df_C). Canlı tahminler sınıf E'dir (test edilmemiş hipotez).
"""
from __future__ import annotations

import datetime as dt
import json
import math
import random
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

from lab.config import Lab

LBD_DIR = Path("research") / "lbd"
CORPUS = LBD_DIR / "corpus.jsonl"
GENERIC = {"computer science", "engineering", "physics", "mathematics", "biology", "chemistry", "materials science",
           "artificial intelligence", "machine learning", "deep learning", "algorithm", "performance", "efficiency",
           "optimization", "simulation", "design", "analysis", "model", "data", "research", "review", "survey",
           "applications", "framework", "method", "approach", "system", "technology"}


def _terms(work: dict) -> list[str]:
    out = []
    for k in work.get("keywords") or []:
        t = " ".join(str(k.get("display_name", "")).lower().split())
        if 2 < len(t) < 60 and t not in GENERIC:
            out.append(t)
    return sorted(set(out))


def load_corpus(lab: Lab) -> list[dict]:
    p = lab.root / CORPUS
    if not p.exists():
        return []
    docs = []
    for line in p.read_text(encoding="utf-8").splitlines():
        try:
            d = json.loads(line)
        except json.JSONDecodeError:
            continue
        if d.get("year") and d.get("terms"):
            docs.append(d)
    return docs


def fetch(lab: Lab, client, seeds: list[str], years: str, per_seed: int = 200, seed: int = 0) -> dict:
    """OpenAlex'ten rastgele örneklem ile derlem büyütür (yalnız id, yıl, anahtar kelime saklanır)."""
    url = lab.config["sources"]["openalex"]["url"]
    mailto = lab.config["sources"]["openalex"].get("mailto", "")
    p = lab.root / CORPUS
    p.parent.mkdir(parents=True, exist_ok=True)
    have = {d["id"] for d in load_corpus(lab)}
    added, errors = 0, []
    with p.open("a", encoding="utf-8") as f:
        for q in seeds:
            try:
                data = client.get_json(url, {"search": q, "filter": f"publication_year:{years},has_abstract:true",
                                             "sample": per_seed, "seed": seed, "per-page": per_seed,
                                             "select": "id,publication_year,keywords", "mailto": mailto})
            except Exception as e:  # bütçe/ağ hatası: kalan tohumlar atlanır, kayıt tutulur
                errors.append({"seed": q, "error": f"{type(e).__name__}: {e}"[:200]})
                if "sınır" in str(e):
                    break
                continue
            for w in data.get("results", []):
                terms = _terms(w)
                if w.get("id") in have or not terms or not w.get("publication_year"):
                    continue
                have.add(w["id"])
                f.write(json.dumps({"id": w["id"], "year": w["publication_year"], "terms": terms, "seed": q},
                                   ensure_ascii=False) + "\n")
                added += 1
    return {"added": added, "total": len(have), "errors": errors, "requests": getattr(client, "count", None)}


class Graph:
    def __init__(self, docs: list[dict], min_df: int = 2, max_df_frac: float = 0.05):
        self.n = len(docs)
        self.df = Counter(t for d in docs for t in set(d["terms"]))
        max_df = max(min_df, int(max_df_frac * self.n))
        self.vocab = {t for t, c in self.df.items() if min_df <= c <= max_df}
        self.co = defaultdict(Counter)
        for d in docs:
            ts = [t for t in d["terms"] if t in self.vocab]
            for a, b in combinations(sorted(set(ts)), 2):
                self.co[a][b] += 1
                self.co[b][a] += 1

    def npmi(self, a: str, b: str) -> float:
        c = self.co[a][b]
        if not c:
            return -1.0
        p_ab, p_a, p_b = c / self.n, self.df[a] / self.n, self.df[b] / self.n
        return math.log(p_ab / (p_a * p_b)) / -math.log(p_ab) if p_ab < 1 else 1.0

    def linked(self, a: str, b: str) -> bool:
        return self.co[a][b] > 0

    def candidates(self, max_links_per_b: int = 40) -> dict[tuple[str, str], dict]:
        """A–C çiftleri (birlikte anılmamış) ve ara kavramlar B; puan = Σ_B min(npmi(A,B), npmi(B,C))."""
        cand: dict[tuple[str, str], dict] = {}
        for b in self.vocab:
            nb = sorted(self.co[b], key=lambda x: -self.npmi(b, x))[:max_links_per_b]
            nb = [x for x in nb if self.npmi(b, x) > 0]
            for a, c in combinations(sorted(nb), 2):
                if self.linked(a, c):
                    continue
                s = min(self.npmi(a, b), self.npmi(b, c))
                e = cand.setdefault((a, c), {"score": 0.0, "links": []})
                e["score"] += s
                e["links"].append((round(s, 3), b))
        for e in cand.values():
            e["links"].sort(reverse=True)
            e["score"] = round(e["score"], 4)
        return cand


def _structural(g: Graph) -> dict[tuple[str, str], dict]:
    """Birlikte anılmamış ve en az bir ortak komşusu olan çiftler için yapısal puanlar."""
    out: dict[tuple[str, str], dict] = {}
    for b in g.vocab:
        nb = sorted(g.co[b])
        if len(nb) < 2:
            continue
        aa = 1.0 / math.log(1 + len(nb))
        for a, c in combinations(nb, 2):
            if g.linked(a, c):
                continue
            e = out.setdefault((a, c), {"cn": 0, "aa": 0.0})
            e["cn"] += 1
            e["aa"] += aa
    return out


SCORERS = {
    "npmi_abc": lambda g, p, st, ab: ab.get(p, {}).get("score", 0.0),
    "common_neighbors": lambda g, p, st, ab: st.get(p, {}).get("cn", 0),
    "adamic_adar": lambda g, p, st, ab: st.get(p, {}).get("aa", 0.0),
    "popularity": lambda g, p, st, ab: g.df[p[0]] * g.df[p[1]],
    "hybrid_aa_pop": lambda g, p, st, ab: st.get(p, {}).get("aa", 0.0) * math.log(1 + g.df[p[0]] * g.df[p[1]]),
}


DEFAULT_METHOD = "hybrid_aa_pop"  # iki bağımsız derlemde geriye dönük testle seçildi (bkz. HANDOFF)


def _pool(g: Graph) -> list[tuple[str, str]]:
    terms = sorted(g.vocab)
    return [(a, c) for a, c in combinations(terms, 2) if not g.linked(a, c)]


def backtest(docs: list[dict], cutoff: int, k: int = 50, seed: int = 0, min_df: int = 2,
             max_df_frac: float = 0.05) -> dict:
    """`cutoff` yılına kadar öğren, sonrasında gerçekleşen yeni birlikte anılmaları tahmin gücüyle ölç."""
    train = [d for d in docs if d["year"] <= cutoff]
    test = [d for d in docs if d["year"] > cutoff]
    g = Graph(train, min_df=min_df, max_df_frac=max_df_frac)
    truth = set()
    for d in test:
        ts = sorted({t for t in d["terms"] if t in g.vocab})
        for a, c in combinations(ts, 2):
            if not g.linked(a, c):
                truth.add((a, c))
    cand = g.candidates()
    ranked = sorted(cand, key=lambda p: (-cand[p]["score"], p))
    pool_size = len(g.vocab) * (len(g.vocab) - 1) // 2 - sum(1 for a in g.co for b in g.co[a] if a < b)
    base_rate = len(truth) / pool_size if pool_size else 0.0
    rng = random.Random(seed)
    pool = _pool(g) if pool_size <= 2_000_000 else None
    rand_hits = (sum(p in truth for p in rng.sample(pool, min(k * 20, len(pool)))) / min(k * 20, len(pool))
                 if pool else base_rate)
    pop = sorted(pool or [], key=lambda p: -(g.df[p[0]] * g.df[p[1]]))[:k]
    res = {"cutoff": cutoff, "train_docs": len(train), "test_docs": len(test), "vocab": len(g.vocab),
           "candidates": len(cand), "pool_pairs": pool_size, "true_new_pairs": len(truth),
           "base_rate": base_rate, "random_precision": rand_hits,
           "popularity_precision_at_k": (sum(p in truth for p in pop) / len(pop)) if pop else None, "k": k}
    # Beş yöntem aynı havuzda yarışır (yapısal yöntemler en az bir ortak komşusu olan çiftleri sıralar).
    st = _structural(g)
    res["methods"] = {}
    for name, fn in SCORERS.items():
        space = pool if name == "popularity" else list(st)
        if not space:
            continue
        top = sorted(space, key=lambda p: (-fn(g, p, st, cand), p))[:k]
        res["methods"][name] = sum(p in truth for p in top) / len(top)
    for kk in sorted({10, 25, k}):
        top = ranked[:kk]
        res[f"lbd_precision_at_{kk}"] = sum(p in truth for p in top) / len(top) if top else None
    pk = res[f"lbd_precision_at_{k}"]
    res["lift_vs_random"] = (pk / base_rate) if (pk is not None and base_rate) else None
    res["lift_vs_popularity"] = (pk / res["popularity_precision_at_k"]) if (pk and res["popularity_precision_at_k"]) else None
    # İsabet listesi varsayılan yöntemle (melez) — NPMI-ABC yalnız karşılaştırma için.
    fn = SCORERS[DEFAULT_METHOD]
    best = sorted(st, key=lambda p: (-fn(g, p, st, cand), p))[:k]
    res["hits_at_k"] = [{"a": a, "c": c, "via": sorted(b for b in g.co[a] if g.linked(b, c))[:3]}
                        for a, c in best if (a, c) in truth]
    res["method"] = DEFAULT_METHOD
    return res


def predict(lab: Lab, k: int = 25, method: str = DEFAULT_METHOD, today: dt.date | None = None) -> dict:
    """Tüm derlemle canlı tahmin: henüz birlikte anılmamış en güçlü A–C çiftleri (sınıf E)."""
    today = today or dt.date.today()
    docs = load_corpus(lab)
    g = Graph(docs)
    st = _structural(g)
    abc = g.candidates()
    fn = SCORERS[method]
    ranked = sorted(st, key=lambda p: (-fn(g, p, st, abc), p))[:k]
    hyps = []
    for a, c in ranked:
        via = sorted(((min(g.npmi(a, b), g.npmi(b, c)), b) for b in g.co[a] if g.linked(b, c)), reverse=True)
        hyps.append({"a": a, "c": c, "score": round(fn(g, (a, c), st, abc), 4), "df_a": g.df[a], "df_c": g.df[c],
                     "common_neighbors": st[(a, c)]["cn"],
                     "via": [{"b": b, "strength": round(x, 3)} for x, b in via[:5]],
                     "question": f"'{a}' ile '{c}' bu derlemde hiç birlikte anılmadı; ortak kavramlar "
                                 f"({', '.join(b for _, b in via[:3])}) üzerinden ilişkili olabilir mi?"})
    out = {"date": today.isoformat(), "method": method, "docs": len(docs), "vocab": len(g.vocab),
           "evidence_class": "E",
           "note": "A ile C literatür derleminde hiç birlikte anılmadı; ortak ara kavramlar (B) üzerinden önerildi. "
                   "Test edilmemiş hipotezdir; derlemin dışında zaten bilinen bir bağlantı olabilir.",
           "hypotheses": hyps}
    d = lab.root / LBD_DIR
    d.mkdir(parents=True, exist_ok=True)
    (d / f"predictions-{today.isoformat()}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n",
                                                             encoding="utf-8")
    return out


def run_backtests(lab: Lab, cutoffs: list[int], k: int = 50, today: dt.date | None = None) -> list[dict]:
    today = today or dt.date.today()
    docs = load_corpus(lab)
    res = [backtest(docs, c, k=k) for c in cutoffs]
    d = lab.root / LBD_DIR
    d.mkdir(parents=True, exist_ok=True)
    (d / f"backtest-{today.isoformat()}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n",
                                                          encoding="utf-8")
    return res
