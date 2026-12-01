"""Keşif motorları: küresel boşluk madenciliği (gaps) ve literatür tabanlı keşif (lbd). Ağsız."""
import datetime as dt
import json

import pytest

from lab import cli, gaps, lbd


class FakeOA:
    """OpenAlex'i taklit eder: A–B, B–C güçlü; A–C hiç yok (gerçek boşluk); A–D bilinen bağlantı."""
    N = 1_000_000
    KW = {"alpha": 1000, "beta": 2000, "gamma": 1500, "delta": 800, "Sel4X": 300}
    CO = {("alpha", "beta"): 400, ("beta", "gamma"): 600, ("alpha", "delta"): 50, ("beta", "delta"): 100,
          ("beta", "Sel4X"): 90, ("alpha", "gamma"): 0, ("alpha", "Sel4X"): 0}

    # Başlık+özet sayımları: alpha–gamma metinde de seyrek (gerçek boşluk); B=beta için gamma oranı yüksek
    TEXT = {("alpha",): 1000, ("beta",): 2000, ("alpha", "gamma"): 1, ("beta", "gamma"): 300,
            ("Sel4X",): 0}

    def __init__(self):
        self.count = 0

    def co(self, x, y):
        return self.CO.get((x, y), self.CO.get((y, x), 0))

    def get_json(self, url, params=None, headers=None):
        self.count += 1
        p = params or {}
        if url == gaps.KEYWORDS:
            t = p["search"]
            return {"results": [{"id": f"https://openalex.org/keywords/{t}", "display_name": t,
                                 "works_count": self.KW.get(t, 0)}] if t in self.KW else []}
        f = p.get("filter", "")
        if "group_by" in p:
            k = f.split("keywords/")[1].split(",")[0]
            return {"meta": {"count": self.KW[k]}, "group_by": [
                {"key": f"https://openalex.org/keywords/{o}", "key_display_name": o, "count": self.co(k, o)}
                for o in self.KW if o != k and self.co(k, o) > 0]}
        if not f:
            return {"meta": {"count": self.N}}
        if "title_and_abstract.search" in f:
            ts = tuple(sorted(x.split(":", 1)[1].strip('"') for x in f.split(",")))
            return {"meta": {"count": self.TEXT.get(ts, 0)}}
        ks = [x.split("keywords/")[1] for x in f.split(",")]
        return {"meta": {"count": self.co(ks[0], ks[1])}}


def test_gap_mining_finds_true_gap_and_flags_artifacts():
    res = gaps.mine(gaps.OA(FakeOA()), "alpha", m=5, verify=5, min_n_c=10)
    by = {g["c"]: g for g in res["gaps"]}
    assert "delta" not in by  # A'nın komşusu: aday değil
    g = by["gamma"]
    assert g["observed"] == 0 and g["path_predicted"] == pytest.approx(1000 * (400 / 1000) * (600 / 2000))
    assert g["gap_ratio"] > 100 and g["artifact_risk"] is None
    assert by["Sel4X"]["artifact_risk"].startswith("özel isim")
    assert res["gaps"][0]["c"] == "gamma"  # yapaylık riski olanlar sona


@pytest.mark.parametrize("a, c, risky", [
    ("lithium-sulfur batteries", "room-temperature sodium-sulfur batteries", True),
    ("automated theorem proving", "seL4", True),
    ("lithium-sulfur batteries", "asymmetric supercapacitor", False),
])
def test_artifact_risk(a, c, risky):
    assert (gaps.artifact_risk(a, c) is not None) == risky


def test_gaps_run_writes_file_and_survives_errors(lab):
    class Broken(FakeOA):
        def get_json(self, url, params=None, headers=None):
            raise OSError("ağ yok")
    out = gaps.run(lab, Broken(), ["alpha"], today=dt.date(2026, 12, 1))
    assert out["errors"] and (lab.root / "research/gaps/2026-12-01.json").exists()
    out = gaps.run(lab, FakeOA(), ["alpha", "yok"], today=dt.date(2026, 12, 1))
    assert out["seeds"][0]["gaps"] and out["seeds"][1]["error"] == "kavram bulunamadı"


def test_rotation():
    items = list("abcdef")
    r1 = cli._rotation(items, 3, dt.date(2026, 12, 1))
    r2 = cli._rotation(items, 3, dt.date(2026, 12, 8))
    assert len(r1) == 3 and len(set(r1)) == 3 and r1 != r2
    assert cli._rotation([], 3, dt.date.today()) == []


def _synthetic_corpus():
    """A–B ve B–C erken yıllarda sık; A–C yalnız geç yıllarda ortaya çıkar (ABC tahmini doğrulanmalı)."""
    docs, i = [], 0
    for y in range(2010, 2021):
        for t in (["aa", "bb"], ["bb", "cc"], ["xx", "yy"], ["aa", "zz"], ["cc", "ww"], ["bb", "ww"]):
            docs.append({"id": f"w{i}", "year": y, "terms": t})
            i += 1
    for y in (2021, 2022):
        for _ in range(3):
            docs.append({"id": f"w{i}", "year": y, "terms": ["aa", "cc"]})
            i += 1
    return docs


def test_backtest_detects_future_link():
    r = lbd.backtest(_synthetic_corpus(), 2020, k=5, max_df_frac=1.0)
    assert r["true_new_pairs"] == 1  # yalnız aa–cc sonradan ortaya çıkar
    # aa–cc ortak komşu (bb) üzerinden adaydır; yapısal yöntemler onu bulmalı
    assert r["methods"]["common_neighbors"] > 0 and r["methods"]["adamic_adar"] > 0
    assert any(h["a"] == "aa" and h["c"] == "cc" for h in r["hits_at_k"])


def test_corpus_load_and_predict(lab):
    p = lab.root / lbd.CORPUS
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("\n".join(json.dumps(d) for d in _synthetic_corpus()) + "\nbozuk\n", encoding="utf-8")
    assert len(lbd.load_corpus(lab)) == len(_synthetic_corpus())
    out = lbd.predict(lab, k=5, today=dt.date(2026, 12, 1))
    assert out["evidence_class"] == "E" and (lab.root / "research/lbd/predictions-2026-12-01.json").exists()


def test_terms_filter_generic():
    w = {"keywords": [{"display_name": "Machine Learning"}, {"display_name": "Spin-Orbit Torque"},
                      {"display_name": "x"}]}
    assert lbd._terms(w) == ["spin-orbit torque"]


def test_cli_gaps(lab_root, capsys, monkeypatch):
    monkeypatch.setattr(cli, "Client", lambda *a, **k: FakeOA())
    assert cli.main(["--root", str(lab_root), "gaps", "--seed", "alpha"]) == 0
    out = capsys.readouterr().out
    assert "gamma" in out and "özel isim" in out


def test_text_check_confirms_real_gap_and_rejects_artifact():
    oa = gaps.OA(FakeOA())
    # yalnız ara-kavram tabanı: güçlü olsa bile en fazla "aday"
    only_b = gaps.text_check(oa, "alpha", "gamma", ["beta"])
    assert only_b["verdict"] == "aday (yalnız ara-kavram tabanı)" and only_b["expected_text"] == 150.0
    real = gaps.text_check(oa, "alpha", "gamma", ["x"], sibs=["beta"])  # kardeş tabanı → doğrulanabilir
    assert real["verdict"] == "metinde doğrulandı" and real["basis"] == "kardeş kavramlar" and real["p_value"] < 0.01

    class Artifact(FakeOA):
        TEXT = {**FakeOA.TEXT, ("alpha", "gamma"): 140}  # metinde beklenen kadar geçiyor → etiket yapaylığı
    art = gaps.text_check(gaps.OA(Artifact()), "alpha", "gamma", ["x"], sibs=["beta"])
    assert art["verdict"] == "yapaylık: metinde boşluk yok"


def test_mine_runs_text_check_on_top_gaps():
    res = gaps.mine(gaps.OA(FakeOA()), "alpha", m=5, verify=5, min_n_c=10)
    top = res["gaps"][0]
    assert top["c"] == "gamma" and top["text_check"]["verdict"] == "aday (yalnız ara-kavram tabanı)"


def test_poisson_cdf():
    assert gaps.poisson_cdf(0, 10) == pytest.approx(4.54e-5, rel=1e-2)
    assert gaps.poisson_cdf(5, 0) == 1.0
    assert 0.04 < gaps.poisson_cdf(6, 11.85) < 0.06


def test_siblings_share_head_noun():
    names = {"lithium-ion batteries": 5.0, "sodium-ion batteries": 3.0, "cycling stability": 9.0,
             "perovskite solar cells": 1.0, "zinc-ion batteries": 2.0, "lithium-sulfur batteries": 9.0}
    assert gaps.siblings("lithium-sulfur batteries", names) == ["lithium-ion batteries", "sodium-ion batteries",
                                                                 "zinc-ion batteries"]
    assert gaps.siblings("CRISPR", names) == []
    sub = {"fully homomorphic encryption": 9.0, "attribute-based encryption": 2.0}
    assert gaps.siblings("homomorphic encryption", sub) == ["attribute-based encryption"]  # alt tür hariç


class FakeOABacktest:
    """Kesim öncesi: A–B güçlü, B–C1..C6 değişik; A–Cx az. Kesim sonrası: yalnız C1 ve C2 patlar."""
    PRE = {"C1": 0, "C2": 1, "C3": 5, "C4": 8, "C5": 2, "C6": 0}
    POST = {"C1": 40, "C2": 30, "C3": 5, "C4": 9, "C5": 2, "C6": 0}

    def resolve(self, term):
        return {"id": "A", "name": term, "n": 1000}

    def neighbors(self, kid, until_year=None):
        assert until_year == 2018  # sızıntı yok: aday seçimi kesim verisiyle
        if kid == "A":
            return 500, {"B1": {"name": "b1", "co": 200}, "B2": {"name": "b2", "co": 100}}
        return 1000, {c: {"name": c, "co": 50 * (i + 1)} for i, c in enumerate(self.PRE)}

    def count(self, filt):
        if "publication_year:2019-2025" in filt and "keywords/C" not in filt:
            return 1000  # A'nın kesim sonrası eser sayısı
        c = filt.split("keywords/")[-1].split(",")[0]
        return (self.POST if "2019-2025" in filt else self.PRE)[c]


def test_backtest_seed_groups_and_closure():
    from lab import gaps
    r = gaps.backtest_seed(FakeOABacktest(), "alpha", cutoff=2018, post_end=2025, pool=6, k=2)
    assert set(r["groups"]) == {"gap", "path", "random", "popular", "matched"}
    rows = {x["c"]: x for g in r["groups"].values() for x in g}
    assert rows["C1"]["post"] == 40 and rows["C1"]["accelerated"]
    assert not rows.get("C6", {"accelerated": False})["accelerated"]
    assert all(len(v) == 2 for v in r["groups"].values())
    s = gaps.summarize_backtest([r])
    assert s["gap"]["pairs"] == 2 and "p_vs_random_growth" in s["gap"]


def test_backtest_statistics_helpers():
    from lab import gaps
    assert gaps.fisher_greater(5, 0, 0, 5) < 0.01
    assert gaps.fisher_greater(0, 5, 5, 0) == 1.0
    assert gaps.perm_test_mean([3.0, 3.1, 2.9, 3.2], [0.0, 0.1, -0.1, 0.2], n=500) < 0.05
    assert gaps.perm_test_mean([0.0, 0.1], [3.0, 3.1], n=500) > 0.5


def test_backtest_summary_excludes_young_seeds():
    from lab import gaps
    row = {"c": "x", "pre": 0, "post": 9, "closed": True, "accelerated": True, "log_growth": 1.0}
    young = {"seed": "llm", "n_a_pre": 40, "kappa": 0.0, "groups": {g: [row] for g in ("gap", "random")}}
    old = {"seed": "ok", "n_a_pre": 5000, "kappa": 0.3, "groups": {g: [row] for g in ("gap", "random")}}
    s = gaps.summarize_backtest([young, old])
    assert s["_excluded"] == ["llm"] and s["gap"]["pairs"] == 1
