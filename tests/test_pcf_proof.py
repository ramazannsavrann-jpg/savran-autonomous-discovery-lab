"""lab/pcf_proof.py — Euler tipi otomatik ispat (ağsız, sympy + mpmath)."""
from fractions import Fraction

import mpmath as mp
import pytest

from lab import pcf_proof as P

E_CAND_1 = ([3, 4, 1], [0, 0, -3, -1])  # a = n²+4n+3, b = −n²(n+3) → 3e/(2e−2)
E_CAND_2 = ([5, 4, 1], [0, 8, 8, 2])  # a = n²+4n+5, b = 2n(n+2)² → e²−1
LN2 = ([2, 3], [0, 0, -2])  # a = 3n+2, b = −2n² → 1/ln 2
APERY = ([5, 27, 51, 34], [0, 0, 0, 0, 0, 0, -1])  # (2n+1)(17n²+17n+5), −n⁶ → 6/ζ(3)
RM_ZETA5 = ([13, 45, 58, 42, 5, 2], [0] * 10 + [-1])  # 64/v = 64ζ(5)+176ζ(3)−273


def _proved(r):
    return r["status"].startswith("ispatlandı") and r["evidence_class"].startswith("A (")


def test_e_candidate_1_proved_and_value():
    r = P.prove(*E_CAND_1)
    assert _proved(r) and r["euler_type"]
    mp.mp.dps = 50
    v = mp.mpf(r["series_value"])
    assert abs(v - 3 * mp.e / (2 * mp.e - 2)) < mp.mpf(10) ** -40
    assert r["closed_form"]["induction_symbolic_check"] is True


def test_e_candidate_2_proved_and_value():
    r = P.prove(*E_CAND_2)
    assert _proved(r)
    mp.mp.dps = 50
    assert abs(mp.mpf(r["series_value"]) - (mp.e ** 2 - 1)) < mp.mpf(10) ** -40


def test_ln2_formula_proved():
    r = P.prove(*LN2)
    assert _proved(r)
    mp.mp.dps = 50
    assert abs(mp.mpf(r["series_value"]) - 1 / mp.log(2)) < mp.mpf(10) ** -40


def test_apery_has_no_factorial_solution():
    r = P.prove(*APERY)
    assert r["status"] == "faktöriyel çözüm bulunamadı"
    assert r["evidence_class"] is None and r["euler_type"] is False


def test_rm_zeta5_proved_with_reliable_digit_threshold():
    r = P.prove(*RM_ZETA5)
    cf = r["closed_form"]
    assert "zeta(5)" in cf["value"] and "zeta(3)" in cf["value"]
    # doğrudan toplam yavaş (~n⁻¹³): güvenilir basamak 50'den az, eşik ona göre iner
    assert r["series_reliable_digits"] < 50
    assert cf["required_digits"] == min(50, r["series_reliable_digits"] - 2)
    assert cf["agrees_with_accelerated_sum_digits"] >= 50
    assert _proved(r)


def test_reliable_digits_estimate_is_conservative():
    """Tahmin edilen güvenilir basamak, gerçek doğrulukla çelişmemeli (en fazla 2 basamak iyimser)."""
    r = P.prove(*RM_ZETA5)
    assert r["series_reliable_digits"] <= r["closed_form"]["agrees_with_series_digits"] + 2


def test_corrupted_factorial_solution_fails_symbolic_check():
    a, b = [Fraction(x) for x in E_CAND_1[0]], [Fraction(x) for x in E_CAND_1[1]]
    sol = P.find_factorial_solution(a, b)
    assert sol is not None and P.verify_solution_symbolic(a, b, sol)
    bad = dict(sol, H=[h + (1 if i == 0 else 0) for i, h in enumerate(sol["H"])])
    assert not P.verify_solution_symbolic(a, b, bad)
    bad_beta = dict(sol, beta=sol["beta"] + 1)
    assert not P.verify_solution_symbolic(a, b, bad_beta)


def test_corrupted_closed_form_fails_induction_check():
    a, b = [Fraction(x) for x in E_CAND_2[0]], [Fraction(x) for x in E_CAND_2[1]]
    sol = P.find_factorial_solution(a, b)
    cf = P.find_exp_closed_form(a, b, sol)
    assert cf is not None and P.verify_closed_form_symbolic(a, b, sol, cf)
    assert not P.verify_closed_form_symbolic(a, b, sol, dict(cf, mu=cf["mu"] * 2))
    assert not P.verify_closed_form_symbolic(a, b, sol, dict(cf, nu=cf["nu"] + 1))


@pytest.mark.parametrize("t,tp,k,finite", [(0, 1, 10, True), (1e-10, 1e-9, 10, True), (1e-30, 1.01e-30, 400, True),
                                           (1, 1, 400, False)])
def test_tail_estimate_shapes(t, tp, k, finite):
    mp.mp.dps = 30
    est = P._tail_estimate(mp.mpf(t), mp.mpf(tp), k, mp)
    assert (est != mp.inf) is finite


def test_annotate_proofs_caches_and_open_candidate_filter():
    conj = [{"a": E_CAND_1[0], "b": E_CAND_1[1], "novelty": "bilinmiyor",
             "literature": {"status": "sözlükte yok (yenilik kanıtı değil)"}},
            {"a": E_CAND_1[0], "b": E_CAND_1[1], "novelty": "bilinmiyor",
             "literature": {"status": "sözlükte yok (yenilik kanıtı değil)"}},
            {"a": APERY[0], "b": APERY[1], "novelty": "bilinmiyor",
             "literature": {"status": "sözlükte yok (yenilik kanıtı değil)"}}]
    cache = {}
    s = P.annotate_proofs(conj, cache)
    assert s == {"checked": 3, "proved": 2, "euler_type": 2, "no_factorial_solution": 1, "series_only": 0}
    assert len(cache) == 2 and conj[0]["proof"] is conj[1]["proof"]
    # Euler tipi ispatlanan aday artık "açık aday" değil; ispatlanamayan (Apéry) açık kalır
    assert [P.is_open_candidate(c) for c in conj] == [False, False, True]
