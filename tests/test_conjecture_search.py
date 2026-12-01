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


def test_extended_constants_known_digits():
    c = cs.constants_extended()
    for k, v in {**cs.KNOWN_PREFIX, **cs.KNOWN_PREFIX_EXT}.items():
        assert str(c[k]).startswith(v), k


def test_polynomial_builders():
    assert cs.symmetric_a((5, 17)) == (5, 27, 51, 34)            # Apéry a(n)
    assert cs.shifted_b(1, 0, 2, -1, 2) == (1, -4, 4)            # (2n − 1)²
    assert cs.shifted_b(-2, 1, 1, 1, 2) == (0, -2, -4, -2)       # −2n(n + 1)²


def test_reduce_equivalence_undoes_linear_transform():
    # a = n·(n+1), b = n²(n+1) ← c(n) = n+1 uygulanmış a = n, b = n
    ra, rb, steps = cs.reduce_equivalence((0, 1, 1), (0, 0, 1, 1))
    assert (ra, rb) == ((0, 1), (0, 1)) and steps


def test_symmetric_space_rediscovers_apery():
    r = cs.run({"space": "symmetric", "sym_degree": 1, "q_lead_max": 17, "q_range": 5, "b_power": 6,
                "b_scales": "-1", "constants": "extended", "constants_only": "zeta3", "mobius_bound": 6,
                "depth": 40, "hp_depth": 300})
    assert r["correct"] and r["controls"]["apery_zeta3"] == {"required": True, "found": True}


def test_mixed_match_finds_zeta5_zeta3_relation():
    from decimal import Decimal, getcontext
    c = cs.constants_extended()
    getcontext().prec = cs.PREC
    fr = cs.pcf_exact((13, 45, 58, 42, 5, 2), (0,) * 10 + (-1,), 2400)
    x = Decimal(fr.numerator) / Decimal(fr.denominator)
    form, rel = cs.mixed_match(x, {"zeta3": c["zeta3"], "zeta5": c["zeta5"]}, digits=30)
    assert form == "1/v" and rel in ({"y": 64, "1": 273, "zeta3": -176, "zeta5": -64},
                                     {"y": -64, "1": -273, "zeta3": 176, "zeta5": 64})
    v, _ = cs.pcf_float((13, 45, 58, 42, 5, 2), (0,) * 10 + (-1,), 60)
    assert cs.float_relation([1 / v, 1.0, float(c["zeta3"]), float(c["zeta5"])], scale=1e14, max_coef=300)


def test_zeta5_mixed_space_rediscovers_ramanujan_machine_formula():
    r = cs.run({"space": "symmetric", "sym_degree": 2, "q_lead_max": 1, "q_range": 19, "b_power": 10,
                "b_scales": "-1", "constants": "extended", "constants_only": "zeta5", "mixed_basis": "zeta3,zeta5",
                "mobius_bound": 4, "depth": 60, "hp_depth": 2400})
    assert r["controls"]["rm_zeta5_mixed"] == {"required": True, "found": True} and r["correct"]
