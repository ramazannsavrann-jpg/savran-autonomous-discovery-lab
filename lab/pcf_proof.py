"""Polinom sürekli kesirler (PCF) için otomatik ispat denemesi — Euler tipi indirgeme.

Gösterim (conjecture_search ile aynı): v = a(0) + b(1)/(a(1) + b(2)/(a(2) + …)),
p_n = a(n)p_{n-1} + b(n)p_{n-2},  p_{-1} = 1, p_0 = a(0);  q_{-1} = 0, q_0 = 1.

Yöntem (üç adım, her biri bağımsız doğrulanır):
1. **Faktöriyel çözüm**: D_n = α·p_n + β·q_n = zⁿ·(n+i)!·(n+j)!·…·H(n) (H polinom) biçiminde bir çözüm aranır.
   Bilinmeyenler (α, β, H'nin katsayıları) doğrusaldır → tam kesirli Gauss eleme. Bulunan D, rekürans
   özdeşliğine **sembolik** olarak (n'ye göre rasyonel fonksiyon özdeşliği) yerleştirilerek doğrulanır.
2. **Euler indirgemesi**: Casorati determinantı W_n = p_n q_{n-1} − p_{n-1} q_n = −∏_{k≤n}(−b(k)) olduğundan
   q_n/D_n = q_0/D_0 + Σ_{k=1}^{n} t_k,  t_k = α·∏_{m≤k}(−b(m)) / (D_k·D_{k-1}).
   t_k hipergeometrik terimdir: kesir bir hipergeometrik serinin Euler dönüşümüdür (Euler 1748; tür klasik).
   Limit: v = (1/S − β)/α,  S = q_0/D_0 + Σ t_k.
3. **Kapalı form (exp ailesi)**: q_n/D_n = μ·Σ_{k=0}^{n+c} z^k/k! + ν + zⁿ·s(n)/((n+j)!·H(n)) biçimi doğrusal
   sistemle aranır; tümevarım adımı R_n − R_{n−1} = t_n ve R_0 = q_0/D_0 sembolik olarak doğrulanır.
   Artık terim → 0 olduğundan S = μ·e^z + ν ve v kapalı formdadır.

Kanıt sınıfı: adım 1–3 tamamsa **A** (bilgisayar cebiriyle doğrulanmış sembolik özdeşlik + tümevarım; ayrıca
D_n ≠ 0 kontrolü). Yalnız 1–2 tamamsa kesir = seri özdeşliği ispatlı, serinin sabite eşitliği sayısal (C).
Euler tipi bir kesir yeni matematik değildir: bilinen bir serinin yeniden yazımıdır (yenilik: yok).
Bu modül deney değildir (ağ yok, dış kod yok); sympy yalnız sembolik doğrulama için kullanılır.
"""
from __future__ import annotations

import itertools
from fractions import Fraction
from math import factorial

# ---------------------------------------------------------------------------------------------------------------
# yardımcılar


def _poly(c, n):
    return sum(Fraction(x) * n ** i for i, x in enumerate(c))


def seqs(a, b, N: int):
    p1, p0, q1, q0 = 1, _poly(a, 0), 0, 1
    P, Q = [Fraction(p0)], [Fraction(q0)]
    for n in range(1, N + 1):
        an, bn = _poly(a, n), _poly(b, n)
        p1, p0 = p0, an * p0 + bn * p1
        q1, q0 = q0, an * q0 + bn * q1
        P.append(Fraction(p0))
        Q.append(Fraction(q0))
    return P, Q


def nullspace(rows: list[list[Fraction]]) -> list[list[Fraction]]:
    """Tam kesirli Gauss eleme ile sıfır uzayı tabanı."""
    m = [r[:] for r in rows]
    ncol = len(m[0]) if m else 0
    piv, r = [], 0
    for c in range(ncol):
        k = next((i for i in range(r, len(m)) if m[i][c] != 0), None)
        if k is None:
            continue
        m[r], m[k] = m[k], m[r]
        inv = 1 / m[r][c]
        m[r] = [x * inv for x in m[r]]
        for i in range(len(m)):
            if i != r and m[i][c] != 0:
                f = m[i][c]
                m[i] = [x - f * y for x, y in zip(m[i], m[r])]
        piv.append(c)
        r += 1
        if r == len(m):
            break
    free = [c for c in range(ncol) if c not in piv]
    basis = []
    for f in free:
        v = [Fraction(0)] * ncol
        v[f] = Fraction(1)
        for i, c in enumerate(piv):
            v[c] = -m[i][f]
        basis.append(v)
    return basis


def solve(rows, rhs):
    """Ax = b (fazla belirlenmiş); tek çözüm yoksa None."""
    ns = nullspace([r + [-y] for r, y in zip(rows, rhs)])
    sols = [v for v in ns if v[-1] != 0]
    if len(ns) != 1 or not sols:
        return None
    v = sols[0]
    return [x / v[-1] for x in v[:-1]]


def _shifts_fact(shifts, n):
    out = 1
    for s in shifts:
        out *= factorial(n + s)
    return out


def _dominant_z(a, b) -> list[Fraction]:
    """Baskın çözümün büyüme oranı zⁿ·(n!)^d için rasyonel z adayları."""
    da = max(i for i, x in enumerate(a) if x) if any(a) else 0
    db = max(i for i, x in enumerate(b) if x) if any(b) else 0
    A, B = Fraction(a[da]), Fraction(b[db])
    if db < 2 * da:
        return [A]
    if db > 2 * da:
        return []
    # r² − A r − B = 0 (db = 2·da)
    disc = A * A + 4 * B
    if disc < 0:
        return []
    num, den = disc.numerator, disc.denominator
    rn, rd = int(round(num ** 0.5)), int(round(den ** 0.5))
    if rn * rn != num or rd * rd != den:
        return []
    s = Fraction(rn, rd)
    return sorted({(A + s) / 2, (A - s) / 2} - {0}, key=abs, reverse=True)


# ---------------------------------------------------------------------------------------------------------------
# 1. faktöriyel çözüm


def find_factorial_solution(a, b, N: int = 28, max_shift: int = 3, max_deg: int = 5):
    da = max(i for i, x in enumerate(a) if x)
    if da == 0:
        return None
    P, Q = seqs(a, b, N)
    for z in _dominant_z(a, b):
        for shifts in itertools.combinations_with_replacement(range(max_shift + 1), da):
            rows = []
            for n in range(N + 1):
                F = Fraction(z) ** n * _shifts_fact(shifts, n)
                rows.append([P[n], Q[n]] + [-F * n ** i for i in range(max_deg + 1)])
            ns = nullspace(rows)
            if len(ns) != 1:
                continue
            v = ns[0]
            al, be, H = v[0], v[1], v[2:]
            if al == 0 or all(h == 0 for h in H):
                continue
            while H and H[-1] == 0:
                H = H[:-1]
            sc = 1 / al  # α = 1 olacak şekilde ölçekle
            return {"alpha": Fraction(1), "beta": be * sc, "z": Fraction(z), "shifts": list(shifts),
                    "H": [h * sc for h in H]}
    return None


# ---------------------------------------------------------------------------------------------------------------
# sembolik doğrulama (sympy)


def _sym():
    import sympy as sp
    return sp, sp.Symbol("n", integer=True, nonnegative=True)


def _sp_poly(c, n):
    import sympy as sp
    return sum(sp.Rational(Fraction(x).numerator, Fraction(x).denominator) * n ** i for i, x in enumerate(c))


def verify_solution_symbolic(a, b, sol) -> bool:
    """D(n) − a(n)D(n−1) − b(n)D(n−2) ≡ 0 (n ≥ 2) rasyonel özdeşlik olarak."""
    sp, n = _sym()
    z = sp.Rational(sol["z"].numerator, sol["z"].denominator)
    H = _sp_poly(sol["H"], n)

    def D_over(m):  # D(n−m) / [z^(n−2)·∏(n−2+s)!]
        r = z ** (2 - m)
        for s in sol["shifts"]:
            r *= sp.rf(n - 1 + s, 2 - m)  # (n−2+s)! → (n−m+s)! oranı: yükselen çarpım
        return r * H.subs(n, n - m)

    expr = D_over(0) - _sp_poly(a, n) * D_over(1) - _sp_poly(b, n) * D_over(2)
    if sp.simplify(sp.expand(sp.expand_func(expr))) != 0:
        return False
    # başlangıç koşulları: rekürans yalnız biçimi doğrular; D_0, D_1 = α·p + β·q tam olarak tutmalı
    # (aksi halde yanlış β ile de "doğrulandı" denirdi — 2026-12-07 negatif testle bulundu)
    P, Q = seqs(a, b, 1)
    return all(Fraction(sol["z"]) ** k * _shifts_fact(sol["shifts"], k) * _poly(sol["H"], k)
               == sol["alpha"] * P[k] + sol["beta"] * Q[k] for k in (0, 1))


def nonvanishing(sol) -> bool:
    """H(n) ≠ 0 tüm n ≥ 0 için (tam sayı köklerini doğrudan dene + kök sınırı)."""
    H = sol["H"]
    if not H:
        return False
    lead = abs(H[-1])
    bound = int(1 + max((abs(h) / lead for h in H[:-1]), default=0)) + 1  # Cauchy kök sınırı
    return all(_poly(H, k) != 0 for k in range(bound + 1))


# ---------------------------------------------------------------------------------------------------------------
# 2. Euler indirgemesi (seri)


def euler_series(a, b, sol, terms: int = 400, dps: int = 80):
    """S = q_0/D_0 + Σ t_k ve v = (1/S − β)/α — mpmath ile yüksek hassasiyet."""
    import mpmath as mp
    mp.mp.dps = dps

    def D(n):
        F = mp.mpf(sol["z"].numerator) / sol["z"].denominator
        r = F ** n
        for s in sol["shifts"]:
            r *= mp.factorial(n + s)
        return r * sum(mp.mpf(h.numerator) / h.denominator * n ** i for i, h in enumerate(sol["H"]))

    S = mp.mpf(1) / D(0)  # q_0 = 1
    prod = mp.mpf(1)
    t_prev = t = mp.mpf(0)
    k = 0
    for k in range(1, terms + 1):
        prod *= -sum(mp.mpf(Fraction(x).numerator) / Fraction(x).denominator * k ** i for i, x in enumerate(b))
        t_prev, t = t, prod / (D(k) * D(k - 1))
        S += t
        if t != 0 and abs(t) < mp.mpf(10) ** (-dps - 5):
            break
    beta = mp.mpf(sol["beta"].numerator) / sol["beta"].denominator
    v = 1 / S - beta
    # kuyruk tahmini → v'nin güvenilir basamak sayısı (sezgisel; terim davranışı son iki terimden)
    tail = _tail_estimate(abs(t), abs(t_prev), k, mp)
    v_err = tail / (S * S) if S != 0 else mp.inf  # d(1/S) = −dS/S²
    digits = dps if v_err == 0 else max(0, min(dps, int(-mp.log10(v_err / max(abs(v), mp.mpf(1))))))
    return S, v, digits


def _tail_estimate(t, t_prev, k, mp):
    """Σ_{j>k} |t_j| için kaba üst tahmin: geometrik ya da cebirsel (t_k ~ k^(−p)) azalma varsayımı."""
    if t == 0:
        return mp.mpf(0)
    if t_prev == 0 or k < 2:
        return mp.inf
    r = t / t_prev
    if r < mp.mpf("0.98"):
        return t * r / (1 - r) * 2  # geometrik/faktöriyel; ×2 güvenlik payı
    p = -mp.log(r) / mp.log(mp.mpf(k) / (k - 1))  # cebirsel üs tahmini
    if p <= mp.mpf("1.05"):
        return mp.inf
    return t * k / (p - 1) * 2


# ---------------------------------------------------------------------------------------------------------------
# 3. exp ailesinde kapalı form + tümevarım


def find_exp_closed_form(a, b, sol, N: int = 26, max_c: int = 3, max_j: int = 5, max_deg: int = 5):
    P, Q = seqs(a, b, N)
    al, be = sol["alpha"], sol["beta"]
    D = [al * p + be * q for p, q in zip(P, Q)]
    Hn = [_poly(sol["H"], n) for n in range(N + 1)]
    for z in [Fraction(1), Fraction(-1), Fraction(2), Fraction(-2), Fraction(1, 2), Fraction(-1, 2),
              Fraction(3), Fraction(-3)]:
        for c in range(max_c + 1):
            E = []
            acc = Fraction(0)
            for k in range(N + max_c + 2):
                acc += z ** k / factorial(k)
                E.append(acc)
            for j in range(max_j + 1):
                rows, rhs = [], []
                for n in range(N + 1):
                    w = z ** n / (factorial(n + j) * Hn[n])
                    rows.append([E[n + c], Fraction(1)] + [w * n ** i for i in range(max_deg + 1)])
                    rhs.append(Q[n] / D[n])
                x = solve(rows, rhs)
                if x is None or x[0] == 0:
                    continue
                s = x[2:]
                while s and s[-1] == 0:
                    s = s[:-1]
                return {"z": z, "c": c, "j": j, "mu": x[0], "nu": x[1], "s": s}
    return None


def verify_closed_form_symbolic(a, b, sol, cf) -> bool:
    """R_n − R_{n−1} = t_n (n ≥ 1) ve R_0 = q_0/D_0 — sembolik."""
    sp, n = _sym()
    R = sp.Rational
    z = R(cf["z"].numerator, cf["z"].denominator)
    zs = R(sol["z"].numerator, sol["z"].denominator)
    H = _sp_poly(sol["H"], n)
    s = _sp_poly(cf["s"], n) if cf["s"] else sp.Integer(0)
    mu = R(cf["mu"].numerator, cf["mu"].denominator)
    c, j = cf["c"], cf["j"]
    # R_n − R_{n−1} = μ z^(n+c)/(n+c)! + [zⁿ s(n)/((n+j)! H(n)) − z^(n−1) s(n−1)/((n−1+j)! H(n−1))]
    lhs = (mu * z ** (n + c) / sp.factorial(n + c)
           + z ** n * s / (sp.factorial(n + j) * H)
           - z ** (n - 1) * s.subs(n, n - 1) / (sp.factorial(n - 1 + j) * H.subs(n, n - 1)))
    # t_n = α ∏_{m≤n}(−b(m)) / (D_n D_{n−1});  ∏(−b(m)) için kapalı form: b'nin kökleriyle Pochhammer
    bp = sp.Poly(_sp_poly(b, n), n)
    lc = bp.LC()
    roots = sp.roots(bp, multiple=True)
    if len(roots) != bp.degree():
        return False
    prodb = (-lc) ** n
    for r in roots:  # ∏_{m=1}^{n} (m − r) = rf(1 − r, n)
        prodb *= sp.rf(1 - r, n)

    def D(m):
        out = zs ** m
        for sh in sol["shifts"]:
            out *= sp.factorial(m + sh)
        return out * H.subs(n, m) if m != n else out * H

    t = R(sol["alpha"].numerator, sol["alpha"].denominator) * prodb / (D(n) * D(n - 1))
    diff = sp.combsimp(sp.expand_func(sp.gammasimp(lhs - t)))
    ok_step = sp.simplify(diff) == 0
    # başlangıç: R_0 = μ Σ_{k≤c} z^k/k! + ν + s(0)/(j! H(0))  ==  q_0/D_0
    P, Q = seqs(a, b, 0)
    D0 = sol["alpha"] * P[0] + sol["beta"] * Q[0]
    R0 = cf["mu"] * sum(cf["z"] ** k / factorial(k) for k in range(c + 1)) + cf["nu"] + \
        (_poly(cf["s"], 0) if cf["s"] else 0) / (factorial(j) * _poly(sol["H"], 0))
    return bool(ok_step) and R0 == Q[0] / D0


def _t_symbolic(b, sol):
    """t_n = α ∏_{m≤n}(−b(m)) / (D_n D_{n−1}) sembolik; b'nin kökleri rasyonel değilse None."""
    sp, n = _sym()
    R = sp.Rational
    zs = R(sol["z"].numerator, sol["z"].denominator)
    H = _sp_poly(sol["H"], n)
    bp = sp.Poly(_sp_poly(b, n), n)
    roots = sp.roots(bp, multiple=True)
    if len(roots) != bp.degree() or not all(r.is_rational for r in roots):
        return None
    prodb = (-bp.LC()) ** n
    for r in roots:
        prodb *= sp.rf(1 - r, n)

    def D(m, Hm):
        out = zs ** m
        for sh in sol["shifts"]:
            out *= sp.factorial(m + sh)
        return out * Hm

    t = R(sol["alpha"].numerator, sol["alpha"].denominator) * prodb / (D(n, H) * D(n - 1, H.subs(n, n - 1)))
    return sp.combsimp(sp.gammasimp(t))


def rational_series_closed_form(a, b, sol, w: dict | None = None):
    """t_n = wⁿ·r(n) (r rasyonel) ise Σ t_n kısmi kesirlerle polilogaritma/ζ değerlerine tam toplanır.

    Σ_{n≥1} wⁿ/(n+r)^m = w^(−r)·(Li_m(w) − Σ_{j=1}^{r} w^j/j^m)  (r ≥ 0 tam sayı).
    w = 1, m = 1 terimleri ancak katsayıları toplamı 0 ise yakınsar (teleskopik); aksi halde reddedilir.
    """
    sp, n = _sym()
    t = _t_symbolic(b, sol)
    if t is None:
        return None
    # w: ardışık oran limitinden (rasyonel fonksiyon ise oran → w)
    ratio = sp.simplify(sp.combsimp(t.subs(n, n + 1) / t))
    if not ratio.is_rational_function(n):
        return None
    wv = sp.limit(ratio, n, sp.oo)
    if not (wv.is_rational and wv != 0):
        return None
    r = sp.simplify(sp.combsimp(t / wv ** n))
    if not r.is_rational_function(n) or abs(wv) > 1:
        return None
    parts = sp.Add.make_args(sp.apart(sp.together(r), n))
    total = sp.Integer(0)
    m1 = {}
    nonlin = []  # indirgenemez ≥2. derece paydalı parçalar: ancak teleskopikse kabul
    for p in parts:
        num, den = sp.fraction(sp.factor(p))
        if den.free_symbols == set() and num.free_symbols == set():
            return None  # sabit/polinom terim → ıraksar
        dpoly = sp.Poly(den, n)
        if dpoly.degree() == 0:
            return None
        fac = sp.factor_list(den)
        if len(fac[1]) != 1 or sp.Poly(fac[1][0][0], n).degree() != 1:
            nonlin.append(p)
            continue
        base, m = fac[1][0]
        bpoly = sp.Poly(base, n)
        lc_b, c0 = bpoly.all_coeffs()
        shift = c0 / lc_b
        if not (shift.is_integer and shift >= 0):
            return None
        coef = num / (fac[0] * lc_b ** m)
        if coef.free_symbols:
            return None
        shift = int(shift)
        tail = sum(wv ** j / sp.Integer(j) ** m for j in range(1, shift + 1))
        if m == 1 and wv == 1:
            m1[shift] = m1.get(shift, 0) + coef  # Σ c_r/(n+r): ancak Σ c_r = 0 ise; değer −Σ c_r H_r
            continue
        total += coef * wv ** (-shift) * (sp.polylog(m, wv) - tail)
    if m1:
        if sp.simplify(sum(m1.values())) != 0:
            return None
        total += sum(-c * sp.harmonic(r_) for r_, c in m1.items())
    if nonlin:
        # U(n) = F(n) − w·F(n+1) aranır: F = paydası "alt" çarpanlardan (kaydırılmış eşi de payda olan) oluşan parçalar.
        # Σ_{n≥1} wⁿ U(n) = w·F(1) (F → 0). İddia sembolik olarak denetlenir; tutmazsa None.
        U = sp.Add(*nonlin)
        facs = {f for p in nonlin for f, _ in sp.factor_list(sp.fraction(sp.factor(p))[1])[1]}

        def _is_upper(f):
            g = sp.expand(f.subs(n, n - 1))
            return any(sp.simplify(g / h).is_number for h in facs if h != f)
        F = sp.Add(*[p for p in nonlin
                     if not any(_is_upper(f) for f, _ in sp.factor_list(sp.fraction(sp.factor(p))[1])[1])])
        if F == 0 or sp.simplify(sp.together(U - (F - wv * F.subs(n, n + 1)))) != 0:
            return None
        num_F, den_F = sp.fraction(sp.together(F))
        if sp.degree(num_F, n) >= sp.degree(den_F, n):
            return None
        total += wv * F.subs(n, 1)
    P, Q = seqs(a, b, 0)
    D0 = sol["alpha"] * P[0] + sol["beta"] * Q[0]
    S0 = sp.Rational((Q[0] / D0).numerator, (Q[0] / D0).denominator)
    S = S0 + total
    S = sp.simplify(S)
    beta = sp.Rational(sol["beta"].numerator, sol["beta"].denominator)
    alpha = sp.Rational(sol["alpha"].numerator, sol["alpha"].denominator)
    v = sp.simplify((1 / S - beta) / alpha)
    return {"w": str(wv), "S": str(S), "value": str(v), "_v": v, "_r": r, "_wv": wv, "_S0": S0}


def _accelerated_value(rs, sol, dps: int = 70):
    """Σ wⁿ r(n) için mpmath nsum (Richardson / Euler–Maclaurin) ile bağımsız yüksek hassasiyetli değer."""
    import mpmath as mp
    sp, n = _sym()
    try:
        mp.mp.dps = dps + 10
        f = sp.lambdify(n, rs["_wv"] ** n * rs["_r"], modules="mpmath")
        S0 = rs["_S0"]
        S = mp.mpf(S0.p) / S0.q + mp.nsum(f, [1, mp.inf])
        beta = mp.mpf(sol["beta"].numerator) / sol["beta"].denominator
        alpha = mp.mpf(sol["alpha"].numerator) / sol["alpha"].denominator
        return (1 / S - beta) / alpha
    except Exception:  # noqa: BLE001 — sağlama başarısızsa yalnız None
        return None
    finally:
        mp.mp.dps = dps


def _fmt_poly(c) -> str:
    terms = []
    for i, x in reversed(list(enumerate(c))):
        if x == 0:
            continue
        xs = str(x)
        terms.append(xs if i == 0 else f"{'' if x == 1 else ('-' if x == -1 else xs + '·')}n{'' if i == 1 else '^' + str(i)}")
    return " + ".join(terms).replace("+ -", "− ") or "0"


def _fmt_value(sol, cf) -> str:
    """v = (1/(μ e^z + ν) − β)/α biçimini metin olarak."""
    ez = "e" if cf["z"] == 1 else f"e^({cf['z']})"
    return f"(1/({cf['mu']}·{ez} + {cf['nu']}) − ({sol['beta']})) / {sol['alpha']}"


def prove(a, b) -> dict:
    """Tek bir formül için üç adımlı ispat denemesi; sonuç sözlüğü (JSON'a yazılabilir)."""
    a = [Fraction(x) for x in a]
    b = [Fraction(x) for x in b]
    out = {"method": "Euler tipi indirgeme (faktöriyel çözüm + Casorati + tümevarım)"}
    sol = find_factorial_solution(a, b)
    if sol is None:
        out.update(status="faktöriyel çözüm bulunamadı", evidence_class=None, euler_type=False)
        return out
    sym_ok = verify_solution_symbolic(a, b, sol)
    nz = nonvanishing(sol)
    sh = "·".join(f"(n+{s})!" if s else "n!" for s in sol["shifts"])
    zt = "" if sol["z"] == 1 else f"({sol['z']})ⁿ·"
    out["factorial_solution"] = {
        "D_n": f"p_n + ({sol['beta']})·q_n = {zt}{sh}·({_fmt_poly(sol['H'])})",
        "symbolic_check": sym_ok, "H_nonzero_for_n_ge_0": nz}
    out["euler_type"] = bool(sym_ok and nz)
    if not out["euler_type"]:
        out.update(status="faktöriyel çözüm doğrulanamadı", evidence_class=None)
        return out
    S, v, v_digits = euler_series(a, b, sol)
    out["series_value"] = str(v)[:60]
    out["series_reliable_digits"] = v_digits
    cf = find_exp_closed_form(a, b, sol)
    if cf is None:
        rs = rational_series_closed_form(a, b, sol)
        if rs is not None:
            import mpmath as mp
            mp.mp.dps = 70
            exact = mp.mpf(str(rs["_v"].evalf(75)))
            digits = int(-mp.log10(abs(exact - v) + mp.mpf(10) ** -69))
            acc = _accelerated_value(rs, sol)
            acc_digits = int(-mp.log10(abs(exact - acc) + mp.mpf(10) ** -69)) if acc is not None else None
            need = min(50, v_digits - 2)
            out["closed_form"] = {"series": f"Σ_(n≥1) ({rs['w']})ⁿ·r(n), r rasyonel → kısmi kesirler",
                                  "S": rs["S"], "value": rs["value"], "agrees_with_series_digits": digits,
                                  "required_digits": need, "agrees_with_accelerated_sum_digits": acc_digits}
            # Kapalı form sembolik (kısmi kesir); sayısal karşılaştırma yalnız sağlama. Doğrudan toplam yavaş
            # yakınsıyorsa (ör. terimler ~n⁻¹³) eşik güvenilir basamağa indirilir ve ivmelendirilmiş toplam da istenir.
            if (need >= 20 and digits >= need and (need >= 50 or (acc_digits or 0) >= 50)) or \
                    (digits >= 50):
                out.update(status="ispatlandı (Euler tipi: rasyonel terimli seri → ζ/polilog)",
                           evidence_class="A (bilgisayar cebiriyle doğrulanmış özdeşlik + kısmi kesir toplamı)")
                return out
            out.update(status="rasyonel seri kapalı formu sayısal olarak tutmadı",
                       evidence_class="A (kesir = seri özdeşliği); seri → sabit eşitliği C (sayısal)")
            return out
        out.update(status="kesir = hipergeometrik seri (ispatlı); serinin kapalı formu bulunamadı",
                   evidence_class="A (kesir = seri özdeşliği); seri → sabit eşitliği C (sayısal)")
        return out
    step_ok = verify_closed_form_symbolic(a, b, sol, cf)
    ez = "e" if cf["z"] == 1 else f"e^{cf['z']}"
    out["closed_form"] = {
        "q_n/D_n": (f"{cf['mu']}·Σ_(k≤n+{cf['c']}) ({cf['z']})^k/k! + {cf['nu']} + ({cf['z']})ⁿ·({_fmt_poly(cf['s'])})"
                    f" / ((n+{cf['j']})!·H(n))"),
        "limit_q_over_D": f"{cf['mu']}·{ez} + {cf['nu']}",
        "value": _fmt_value(sol, cf), "induction_symbolic_check": step_ok}
    if step_ok:
        import mpmath as mp
        mp.mp.dps = 60
        val = (1 / (mp.mpf(cf["mu"].numerator) / cf["mu"].denominator * mp.e ** (mp.mpf(cf["z"].numerator) / cf["z"].denominator)
                    + mp.mpf(cf["nu"].numerator) / cf["nu"].denominator) - mp.mpf(sol["beta"].numerator) / sol["beta"].denominator)
        out["closed_form"]["agrees_with_series_digits"] = int(-mp.log10(abs(val - v) + mp.mpf(10) ** -59))
        out.update(status="ispatlandı (Euler tipi: bilinen serinin kesir hali)",
                   evidence_class="A (bilgisayar cebiriyle doğrulanmış özdeşlik + tümevarım)")
    else:
        out.update(status="kapalı form adayı bulundu ama tümevarım doğrulanamadı",
                   evidence_class="A (kesir = seri özdeşliği); seri → sabit eşitliği C (sayısal)")
    return out


# ---------------------------------------------------------------------------------------------------------------
# toplu kullanım (CLI `conjectures check`)

PROOF_KEYS = ("status", "evidence_class", "euler_type", "series_reliable_digits", "factorial_solution", "closed_form")


def is_proved(proof: dict | None) -> bool:
    return bool(proof) and str(proof.get("status", "")).startswith("ispatlandı")


def annotate_proofs(conjectures: list[dict], cache: dict | None = None) -> dict:
    """Her formüle `proof` alanı ekler (aynı (a, b) bir kez ispatlanır); özet döndürür."""
    cache = {} if cache is None else cache
    summ = {"checked": 0, "proved": 0, "euler_type": 0, "no_factorial_solution": 0, "series_only": 0}
    for c in conjectures:
        k = (tuple(str(x) for x in c["a"]), tuple(str(x) for x in c["b"]))
        if k not in cache:
            try:
                r = prove(c["a"], c["b"])
            except Exception as e:  # noqa: BLE001 — tek formülün hatası tüm kontrolü durdurmaz
                r = {"status": f"ispat aracı hata verdi: {type(e).__name__}", "evidence_class": None, "euler_type": False}
            cache[k] = {x: r[x] for x in PROOF_KEYS if x in r}
        c["proof"] = cache[k]
        summ["checked"] += 1
        summ["proved"] += is_proved(c["proof"])
        summ["euler_type"] += bool(c["proof"].get("euler_type"))
        summ["no_factorial_solution"] += c["proof"]["status"] == "faktöriyel çözüm bulunamadı"
        summ["series_only"] += c["proof"]["status"].startswith("kesir = hipergeometrik seri")
    return summ


def is_open_candidate(c: dict) -> bool:
    """Sözlükte yok, klasik değil ve Euler tipi olarak ispatlanmamış formül (yenilik hâlâ E)."""
    return (not (c.get("literature") or {}).get("status", "").startswith("bilinen")
            and not c.get("novelty", "").startswith(("büyük olasılıkla", "bilinen formun"))
            and not (is_proved(c.get("proof")) and (c.get("proof") or {}).get("euler_type")))
