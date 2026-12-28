"""H-C1 metin boşluğu geriye dönük testi (lab/gaps_text.py). Ağsız: OpenAlex taklit edilir."""
import datetime as dt
import json

import pytest

from lab import cli, gaps, gaps_text

A = "alpha batteries"
SIBS = {"beta batteries": 4000, "gamma batteries": 2000, "tiny batteries": 30}
CANDS = [f"c{i}" for i in range(8)]


class FakeOAText:
    """A'nın kesim öncesi etiket ağı: A–B (hub), B–c0..c7 ve B–kardeşler. Başlık+özet sayımları yıllara göre.
    c0, c1: kardeşlerde sık, A'da seyrek (metin boşluğu); sonrasında A–c0/c1 hızla büyür (öngörü doğru).
    c2..c7: kardeşlere göre eksik değil; A'daki payları sabit kalır."""

    def __init__(self, gap_grows=True):
        self.count = 0
        self.gap_grows = gap_grows

    def text(self, terms, years):
        pre = years.startswith("<")
        ts = set(terms)
        if len(ts) == 1:
            t = terms[0]
            if t == A:
                return 2000 if pre else 4000
            return SIBS.get(t, 0) if pre else SIBS.get(t, 0) * 2
        (x,) = [t for t in ts if t in CANDS]
        i = CANDS.index(x)
        other = (ts - {x}).pop()
        if other == A:
            if i < 2:
                return 2 if pre else (200 if self.gap_grows else 4)
            base = 10 + i * 5 if i % 2 else 2 + i
            return base if pre else base * 2
        if other in SIBS:
            n = SIBS[other]
            return int(n * (0.05 if i < 2 else 0.002))
        return 0

    def get_json(self, url, params=None, headers=None):
        self.count += 1
        p = params or {}
        if url == gaps.KEYWORDS:
            t = p["search"]
            return {"results": [{"id": f"https://openalex.org/keywords/{t.replace(' ', '_')}", "display_name": t,
                                 "works_count": 1000}]}
        f = p.get("filter", "")
        if "group_by" in p:
            k = f.split("keywords/")[1].split(",")[0]
            if k == A.replace(" ", "_"):
                return {"meta": {"count": 1000}, "group_by": [
                    {"key": "https://openalex.org/keywords/hub", "key_display_name": "hub", "count": 500}]}
            if k == "hub":
                g = [{"key": f"https://openalex.org/keywords/{c}", "key_display_name": c, "count": 100 - i}
                     for i, c in enumerate(CANDS)]
                g += [{"key": f"https://openalex.org/keywords/{s.replace(' ', '_')}", "key_display_name": s,
                       "count": 50} for s in SIBS]
                return {"meta": {"count": 2000}, "group_by": g}
            return {"meta": {"count": 0}, "group_by": []}
        if "title_and_abstract.search" in f:
            parts = f.split(",")
            years = [x for x in parts if x.startswith("publication_year:")][0].split(":", 1)[1]
            terms = tuple(x.split(":", 1)[1].strip('"') for x in parts if x.startswith("title_and_abstract"))
            return {"meta": {"count": self.text(terms, years)}}
        return {"meta": {"count": 0}}


def test_seed_selects_text_gap_and_matched_control():
    r = gaps_text.backtest_text_seed(gaps.OA(FakeOAText()), A, pool=8, k=2, n_sib=2)
    assert "error" not in r
    assert set(r["siblings"]) == {"beta batteries", "gamma batteries"}  # en büyük iki kardeş; 'tiny' alınmaz
    assert set(r["groups"]["gap"]) == {"c0", "c1"}
    assert len(r["groups"]["matched"]) == 2 and not set(r["groups"]["matched"]) & {"c0", "c1"}
    by = {x["c"]: x for x in r["rows"]}
    # havuzlu kardeş oranı 0,05 → beklenen 2000·0,05 = 100, gözlenen 2
    assert by["c0"]["expected_pre"] == pytest.approx(100, rel=0.01) and by["c0"]["text_ratio"] > 30
    assert by["c0"]["log_growth"] > 3 and abs(by["c3"]["log_growth"]) < 0.1


def test_small_sibling_basis_excluded(monkeypatch):
    monkeypatch.setattr(gaps_text, "MIN_SIB_TEXT", 10_000)
    r = gaps_text.backtest_text_seed(gaps.OA(FakeOAText()), A, pool=8, k=2)
    assert "kardeş tabanı küçük" in r["error"]


def test_summary_verdicts():
    def seed(name, grows):
        return {**gaps_text.backtest_text_seed(gaps.OA(FakeOAText(grows)), A, pool=8, k=2), "seed": name}
    pos = gaps_text.summarize([seed(f"s{i}", True) for i in range(8)])
    assert pos["primary"]["n_seeds"] == 8 and pos["primary"]["mean_diff"] > 0
    assert pos["primary"]["p"] == pytest.approx(1 / 256, abs=1e-4) and pos["verdict"].startswith("öngörü gücü var")
    neg = gaps_text.summarize([seed(f"s{i}", False) for i in range(8)])
    assert neg["verdict"].startswith("öngörü gücü yok")
    few = gaps_text.summarize([seed("s0", True)])
    assert few["verdict"].startswith("yetersiz veri")


def test_signflip_and_spearman():
    assert gaps_text.signflip([1.0] * 8) == pytest.approx(1 / 256)
    assert gaps_text.signflip([1.0, -1.0]) == pytest.approx(0.75)
    assert gaps_text.signflip([]) == 1.0
    assert gaps_text.spearman([1, 2, 3], [3, 2, 1]) == pytest.approx(-1)
    assert gaps_text.spearman([1, 2, 3, 4], [1, 1, 2, 2]) > 0.8


def test_run_is_cumulative_and_pending(lab):
    out = gaps_text.run(lab, FakeOAText(), [A], pool=8, k=2, today=dt.date(2026, 12, 14))
    assert out["done"] == [A] and not out["errors"]
    p = lab.root / "research/gaps/textbacktest-2018-all.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    assert d["hypothesis"] == "H-future-technologies-002" and d["seeds"][0]["seed"] == A
    assert gaps_text.pending(lab, [A, "other"]) == ["other"]

    class Broken(FakeOAText):
        def get_json(self, url, params=None, headers=None):
            raise OSError("HTTP 429")
    out = gaps_text.run(lab, Broken(), ["other"], today=dt.date(2026, 12, 15))
    assert out["errors"] and out["done"] == [A]  # hata kaydedilmez, tohum sonraki çalıştırmaya kalır
    assert gaps_text.pending(lab, [A, "other"]) == ["other"]


def test_cli_text_backtest(lab_root, monkeypatch, capsys):
    seen = {}

    def fake_run(lab, client, seeds, cutoff=2018, **kw):
        seen["seeds"] = seeds
        return {"summary": gaps_text.summarize([]), "errors": [], "requests": 0, "done": []}
    monkeypatch.setattr(gaps_text, "run", fake_run)
    assert cli.main(["--root", str(lab_root), "gaps", "--text-backtest"]) == 0
    assert len(seen["seeds"]) == 2  # config: gap_textbacktest_seeds_per_run
    assert "karar: yetersiz veri" in capsys.readouterr().out


def test_report_shows_text_backtest(lab):
    from lab import report
    gaps_text.run(lab, FakeOAText(), [A], pool=8, k=2, today=dt.date(2026, 12, 14))
    md = report.render(lab, report.collect(lab, "2026-W51"))
    assert "H-C1" in md


# --- 2026-12-28: sıfır modeli (seçim kuralı + sayım gürültüsü) ---

def _seed(name, grows):
    return {**gaps_text.backtest_text_seed(gaps.OA(FakeOAText(grows)), A, pool=8, k=2), "seed": name}


def test_select_groups_reproduces_backtest():
    r = _seed(A, True)
    g = gaps_text.select_groups(r["rows"], r["seed"], r["cutoff"], k=2)
    assert g == {"gap": r["groups"]["gap"], "matched": r["groups"]["matched"]}


def test_poisson_sampler_mean():
    import random
    r = random.Random(1)
    for lam in (0.0, 3.0, 200.0):
        xs = [gaps_text._poisson(r, lam) for _ in range(4000)]
        assert sum(xs) / len(xs) == pytest.approx(lam, abs=0.15 + 0.03 * lam)


def test_selection_null_separates_real_effect_from_noise():
    real = gaps_text.selection_null([_seed(f"s{i}", True) for i in range(4)], sims=200)
    assert real["observed"] > real["null_q95"] and real["p_null"] < 0.01
    flat = gaps_text.selection_null([_seed(f"s{i}", False) for i in range(4)], sims=200)
    assert flat["p_null"] > 0.05  # gerçek etki yok → gözlenen fark sıfır dağılımın içinde
    assert gaps_text.selection_null([], sims=10)["error"]


def test_calibrate_trend_sd_detects_overdispersion():
    base = [_seed(f"s{i}", False) for i in range(3)]
    assert gaps_text.calibrate_trend_sd(base, reps=5)["trend_sd"] == 0.0  # fake veri gürültüsüz: ek dağılım yok
    import copy
    noisy = copy.deepcopy(base)
    for s in noisy:
        for j, x in enumerate(s["rows"]):
            x["log_growth"] += 1.5 if j % 2 else -1.5
    c = gaps_text.calibrate_trend_sd(noisy, reps=5)
    assert c["observed_var"] > c["poisson_var"] and c["trend_sd"] > 0.5


def test_cli_text_null(lab, capsys):
    gaps_text.run(lab, FakeOAText(), [A], pool=8, k=2, today=dt.date(2026, 12, 14))
    assert cli.main(["--root", str(lab.root), "gaps", "--text-null", "--sims", "50"]) == 0
    out = capsys.readouterr().out
    assert "sıfır modeli" in out and "calibrated" in out
    d = json.loads((lab.root / "research/gaps/textbacktest-2018-null.json").read_text(encoding="utf-8"))
    assert d["preregistered"] is False and 0 < d["calibrated"]["sims"] <= 50  # boşluksuz turlar sayılmaz
