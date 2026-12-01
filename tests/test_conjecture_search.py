from fractions import Fraction

from lab.experiments import runner
from lab.experiments.modules import conjecture_search as cs


def test_constants_match_known_digits():
    c = cs.constants()
    for k, v in cs.KNOWN_PREFIX.items():
        assert str(c[k]).startswith(v), k


def test_pcf_exact_four_over_pi():
    fr = cs.pcf_exact((1, 2), (0, 0, 1), 400)
    assert abs(float(fr) - 4 / 3.141592653589793) < 1e-12


def test_pcf_float_rejects_terminating_and_detects_convergence():
    assert cs.pcf_float((1, 1), (0, 1), 20) is not None
    assert cs.pcf_float((1, 0), (1, -1), 20) is None  # b(1) = 0 → sonlu kesir


def test_dense_search_rediscovers_4_over_pi():
    r = cs.run({"space": "dense", "coef_range": 2, "mobius_bound": 4, "depth": 120, "hp_depth": 1200})
    assert r["correct"] and r["metrics"]["rediscovered_4_over_pi"]
    assert r["metrics"]["trivial_periodic_excluded"] > 0  # periyodik kesir → ikinci derece irrasyonel elendi
    assert all(c["digits_matched"] >= 30 and c["evidence_class"] == "C" for c in r["conjectures"])


def test_sparse_search_rediscovers_catalan_formula():
    # Ramanujan Machine (2021) türü: a(n) = 3n² + 3n + 1, b(n) = −2n⁴ → 1/(2G)
    r = cs.run({"space": "sparse", "coef_range": 3, "a_degree": 2, "b_scale": 2, "b_min_degree": 4,
                "b_max_degree": 4, "mobius_bound": 3, "depth": 200, "hp_depth": 2500})
    cat = [c for c in r["conjectures"] if "catalan" in c["value"]]
    assert any(c["a"][:3] == [1, 3, 3] and c["b"] == [0, 0, 0, 0, -2] and c["digits_matched"] >= 60 for c in cat)


def test_runner_executes_allowlisted_module(lab):
    rec = runner.run(lab, "conjecture_search", {"space": "dense", "coef_range": 1, "mobius_bound": 3,
                                                "depth": 80, "hp_depth": 600}, force=True)
    assert rec["status"] == "ok", rec.get("error")  # R=1 uzayı 4/π'yi içermez → kontrol zorunlu değil
    assert "conjectures" in rec


def test_contains_4_over_pi():
    assert cs._contains_4_over_pi({"space": "dense", "coef_range": 2})
    assert not cs._contains_4_over_pi({"space": "dense", "coef_range": 1})
    assert not cs._contains_4_over_pi({"space": "sparse", "coef_range": 6, "b_min_degree": 4, "b_max_degree": 4})
