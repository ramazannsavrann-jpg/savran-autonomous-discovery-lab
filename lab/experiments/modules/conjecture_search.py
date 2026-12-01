"""Sayısal varsayım arama (keşif mekanizması 2) — Ramanujan Machine yaklaşımı, saf Python.

Polinom sürekli kesirler (PCF): değer = a(0) + b(1)/(a(1) + b(2)/(a(2) + …)),
a(n) = a0 + a1·n + a2·n², b(n) = b0 + b1·n + b2·n²  (katsayılar [-R, R]).
Yakınsayan ve rasyonel olmayan her PCF değeri, temel sabitlerin Möbius dönüşümleriyle
(c0 + c1·K)/(c2 + c3·K), |ci| ≤ B karşılaştırılır. Eşleşmeler tam sayı özyinelemesi ve 60 basamaklı
Decimal ile yeniden doğrulanır; eşleşen basamak sayısı raporlanır.

Genişletme (2026-12-01, HANDOFF B): `constants` = base | extended (ζ(5), Γ(1/4), Gauss/lemniskat sabitleri ve
karma çarpım/oranlar: π·ln2, ζ(3)/π², G/π …); yeni uzaylar:
  "shifted":   b(n) = s·nᵏ·(c·n + t)ᵐ, a(n) yoğun (katsayılar [-R, R])
  "symmetric": a(n) = (2n+1)·Q(n(n+1)), b(n) = s·n^p   (Apéry tipi; ζ(3) için Q(x) = 17x + 5, s = −1, p = 6)
Kontrol formülleri (4/π, Apéry 6/ζ(3)): uzay içeriyorsa bulunması zorunludur. Γ(1/4) için bilinen Ramanujan kesri
(a = 4, b = (2n−1)²) polinom hızında yakınsar; yakınsama süzgeci (|v(d) − v(d/2)| < 1e-9) bu tür kesirleri eler —
bu, yöntemin bilinen bir kör noktasıdır (yavaş yakınsayan formüller taranmaz).

Kanıt sınıfı C (sayısal destek). Yenilik kontrolü (literatürde var mı) bu modülde YAPILMAZ.
Doğruluk kontrolü: (1) sabitler bilinen ilk 20 basamakla eşleşir; (2) arama klasik 4/π kesrini
(a = 2n+1, b = n²) yeniden bulur.
"""
import bisect
import math
import time
from decimal import Decimal, getcontext
from fractions import Fraction

PREC = 70
KNOWN_PREFIX = {  # doğrulama için bilinen ilk basamaklar
    "pi": "3.14159265358979323846", "e": "2.71828182845904523536", "ln2": "0.69314718055994530941",
    "zeta3": "1.20205690315959428539", "catalan": "0.91596559417721901505",
}
KNOWN_PREFIX_EXT = {
    "zeta5": "1.03692775514336992633", "gamma14": "3.62560990822190831193", "gauss": "0.83462684167407318628",
    "lemniscate": "2.62205755429211981046",
}


def _atan_inv(x: int) -> Decimal:
    getcontext().prec = PREC + 5
    x2, term, s, n, sign = x * x, Decimal(1) / x, Decimal(0), 1, 1
    while term > Decimal(10) ** -(PREC + 3):
        s += sign * term / n
        term /= x2
        n += 2
        sign = -sign
    return s


def constants() -> dict:
    getcontext().prec = PREC + 5
    pi = 16 * _atan_inv(5) - 4 * _atan_inv(239)
    e = Decimal(1).exp()
    ln2 = Decimal(2).ln()
    z3, k, f = Decimal(0), 1, None  # Apéry hızlı serisi: ζ(3) = 5/2 Σ (-1)^{k+1} (k!)² / (k³ (2k)!)
    kf, k2f = 1, 2
    while True:
        term = Decimal(kf * kf) / (Decimal(k) ** 3 * k2f)
        if term < Decimal(10) ** -(PREC + 3):
            break
        z3 += term if k % 2 else -term
        k += 1
        kf *= k
        k2f *= (2 * k - 1) * (2 * k)
    z3 *= Decimal(5) / 2
    s, k, num, den = Decimal(0), 0, 1, 1  # Catalan: G = π/8·ln(2+√3) + 3/8 Σ (k!)²/((2k)!(2k+1)²)
    while True:
        term = Decimal(num) / (den * (2 * k + 1) ** 2)
        if term < Decimal(10) ** -(PREC + 3):
            break
        s += term
        k += 1
        num *= k * k
        den *= (2 * k - 1) * (2 * k)
    cat = pi / 8 * (2 + Decimal(3).sqrt()).ln() + Decimal(3) / 8 * s
    return {"pi": pi, "e": e, "ln2": ln2, "zeta3": z3, "catalan": cat, "pi^2": pi * pi,
            "sqrt2": Decimal(2).sqrt(), "sqrt3": Decimal(3).sqrt(), "phi": (1 + Decimal(5).sqrt()) / 2,
            "ln3": Decimal(3).ln(), "e^2": e * e}


def _zeta_borwein(s_: int, n: int = 110) -> Decimal:
    """ζ(s) Borwein'in alterne seri algoritmasıyla (hata ≈ 3/(3+√8)ⁿ, n = 110 → ~84 basamak)."""
    getcontext().prec = PREC + 10
    d, term = [], Fraction(0)
    acc = 0
    for i in range(n + 1):  # d_k = n Σ_{i≤k} (n+i−1)! 4^i / ((n−i)! (2i)!)
        acc += Fraction(math.factorial(n + i - 1) * 4 ** i, math.factorial(n - i) * math.factorial(2 * i))
        d.append(n * acc)
    dn = d[n]
    eta = Fraction(0)
    for k in range(n):
        eta += Fraction((-1) ** k) * (d[k] - dn) / (k + 1) ** s_
    eta = -eta / dn
    z = eta / (1 - Fraction(1, 2 ** (s_ - 1)))
    return Decimal(z.numerator) / Decimal(z.denominator)


def _agm(a: Decimal, b: Decimal) -> Decimal:
    eps = Decimal(10) ** -(PREC + 5)
    while abs(a - b) > eps:
        a, b = (a + b) / 2, (a * b).sqrt()
    return a


def constants_extended() -> dict:
    """Ramanujan Machine'in ana taramalarında olmayan/az taranan sabitler + karma çarpım/oranlar."""
    base = constants()
    getcontext().prec = PREC + 5
    pi, ln2, z3, cat = base["pi"], base["ln2"], base["zeta3"], base["catalan"]
    z5 = _zeta_borwein(5)
    getcontext().prec = PREC + 5
    gauss = 1 / _agm(Decimal(1), Decimal(2).sqrt())            # G = 1/AGM(1, √2) = Γ(1/4)²/(2π)^{3/2}
    gamma14 = ((2 * pi) ** 3).sqrt() * gauss                   # Γ(1/4)² = (2π)^{3/2}·G
    gamma14 = gamma14.sqrt()
    ext = {"zeta5": z5, "gamma14": gamma14, "gauss": gauss, "lemniscate": pi * gauss,
           "gamma14^2/pi": gamma14 ** 2 / pi, "gamma14^4/pi^2": gamma14 ** 4 / (pi * pi),
           "zeta5/pi^4": z5 / pi ** 4, "zeta5/zeta3": z5 / z3,
           "pi*ln2": pi * ln2, "ln2/pi": ln2 / pi, "ln2^2": ln2 * ln2, "pi*sqrt2": pi * base["sqrt2"],
           "pi*sqrt3": pi * base["sqrt3"], "pi^3": pi ** 3, "zeta3/pi^2": z3 / (pi * pi),
           "zeta3/pi^3": z3 / pi ** 3, "catalan/pi": cat / pi, "e*pi": base["e"] * pi, "e/pi": base["e"] / pi,
           "ln(1+sqrt2)": (1 + base["sqrt2"]).ln(), "sqrt(pi)": pi.sqrt()}
    return {**base, **ext}


def _poly(c, n):
    v = 0
    for coef in reversed(c):
        v = v * n + coef
    return v


def _pmul(p, q):
    out = [0] * (len(p) + len(q) - 1)
    for i, x in enumerate(p):
        for j, y in enumerate(q):
            out[i + j] += x * y
    return out


def _ppow(p, k):
    out = [1]
    for _ in range(k):
        out = _pmul(out, p)
    return out


def shifted_b(s_, k, c, t, m):
    """b(n) = s·nᵏ·(c·n + t)ᵐ katsayıları (artan dereceye göre)."""
    return tuple(_pmul([0] * k + [s_], _ppow([t, c], m)))


def symmetric_a(q):
    """a(n) = (2n+1)·Q(n(n+1)), Q(x) = q0 + q1·x + q2·x² …"""
    x = [0, 1, 1]  # n(n+1)
    acc = [0]
    for i, qi in enumerate(q):
        term = [qi * v for v in _ppow(x, i)]
        acc = [u + v for u, v in zip(acc + [0] * (len(term) - len(acc)), term + [0] * (len(acc) - len(term)))]
    return tuple(_pmul([1, 2], acc))


def pcf_float(a, b, depth):
    """Ölçeklemeli kayan nokta özyineleme; (değer, önceki derinlikteki değer) ya da None."""
    p1, p0, q1, q0 = 1.0, float(_poly(a, 0)), 0.0, 1.0
    prev = None
    for n in range(1, depth + 1):
        an, bn = _poly(a, n), _poly(b, n)
        if bn == 0:
            return None  # sonlu kesir → rasyonel
        p1, p0 = p0, an * p0 + bn * p1
        q1, q0 = q0, an * q0 + bn * q1
        m = max(abs(p0), abs(q0), 1e-300)
        if m > 1e100:
            p0, p1, q0, q1 = p0 / m, p1 / m, q0 / m, q1 / m
        if n == depth // 2 and q0:
            prev = p0 / q0
    if not q0 or not math.isfinite(p0 / q0):
        return None
    return p0 / q0, prev


def pcf_exact(a, b, depth) -> Fraction | None:
    p1, p0, q1, q0 = 1, _poly(a, 0), 0, 1
    for n in range(1, depth + 1):
        an, bn = _poly(a, n), _poly(b, n)
        p1, p0 = p0, an * p0 + bn * p1
        q1, q0 = q0, an * q0 + bn * q1
    return Fraction(p0, q0) if q0 else None


def mobius_table(consts: dict, bound: int):
    rows = []
    for name, K in consts.items():
        k = float(K)
        for c0 in range(-bound, bound + 1):
            for c1 in range(-bound, bound + 1):
                for c2 in range(-bound, bound + 1):
                    for c3 in range(-bound, bound + 1):
                        if (c1 == 0 and c3 == 0) or math.gcd(math.gcd(c0, c1), math.gcd(c2, c3)) != 1:
                            continue
                        den = c2 + c3 * k
                        if abs(den) < 1e-9 or c1 * c2 == c0 * c3:  # sabit (K'den bağımsız) dönüşüm
                            continue
                        first = next(v for v in (c0, c1, c2, c3) if v)
                        if first < 0:  # işaret normalizasyonu: (−c) ile c aynı dönüşüm
                            continue
                        rows.append(((c0 + c1 * k) / den, name, (c0, c1, c2, c3)))
    rows.sort(key=lambda r: r[0])
    return rows


def lll(B, delta=0.75):
    """Küçük boyutlu LLL indirgemesi (tam sayı satırlar, kesirli Gram–Schmidt; boyut ≤ 6 için yeterince hızlı)."""
    B = [list(r) for r in B]
    n = len(B)

    def dot(u, v):
        return sum(x * y for x, y in zip(u, v))

    def gs():
        Bs, mu = [], [[Fraction(0)] * n for _ in range(n)]
        for i in range(n):
            v = [Fraction(x) for x in B[i]]
            for j in range(i):
                mu[i][j] = dot(B[i], Bs[j]) / dot(Bs[j], Bs[j])
                v = [a - mu[i][j] * b for a, b in zip(v, Bs[j])]
            Bs.append(v)
        return Bs, mu
    Bs, mu = gs()
    k = 1
    while k < n:
        for j in range(k - 1, -1, -1):
            q = round(mu[k][j])
            if q:
                B[k] = [a - q * b for a, b in zip(B[k], B[j])]
                Bs, mu = gs()
        if dot(Bs[k], Bs[k]) >= (delta - mu[k][k - 1] ** 2) * dot(Bs[k - 1], Bs[k - 1]):
            k += 1
        else:
            B[k], B[k - 1] = B[k - 1], B[k]
            Bs, mu = gs()
            k = max(k - 1, 1)
    return B


def int_relation(xs, digits: int = 40, max_coef: int = 10 ** 4):
    """Σ cᵢ·xᵢ = 0 olan küçük tam sayı cᵢ ara (xs Decimal). Bulunamazsa None."""
    scale = 10 ** digits
    n = len(xs)
    B = [[1 if j == i else 0 for j in range(n)] + [int((xs[i] * scale).to_integral_value())] for i in range(n)]
    for row in lll(B):
        c = row[:n]
        if any(c) and max(map(abs, c)) <= max_coef and abs(row[n]) <= n * max_coef:
            return c
    return None


def float_relation(xs, scale: float = 1e12, max_coef: int = 3000):
    """Kayan noktalı hızlı ön süzgeç: küçük LLL (boyut ≤ 5). Aday ilişki ya da None (kesin doğrulama ayrıca yapılır)."""
    n = len(xs)
    B = [[float(i == j) for j in range(n)] + [xs[i] * scale] for i in range(n)]
    for _ in range(200):
        Bs, mu = [], [[0.0] * n for _ in range(n)]
        for i in range(n):
            v = B[i][:]
            for j in range(i):
                d = sum(x * x for x in Bs[j])
                mu[i][j] = sum(x * y for x, y in zip(B[i], Bs[j])) / d
                v = [a - mu[i][j] * b for a, b in zip(v, Bs[j])]
            Bs.append(v)
        swapped = False
        for k in range(1, n):
            for j in range(k - 1, -1, -1):
                q = round(sum(x * y for x, y in zip(B[k], Bs[j])) / sum(x * x for x in Bs[j]))
                if q:
                    B[k] = [a - q * b for a, b in zip(B[k], B[j])]
            nk = sum(x * x for x in B[k]) - sum((sum(x * y for x, y in zip(B[k], Bs[j])) ** 2) / sum(x * x for x in Bs[j]) for j in range(k - 1))
            nk1 = sum(x * x for x in Bs[k - 1])
            if nk < 0.75 * nk1:
                B[k], B[k - 1] = B[k - 1], B[k]
                swapped = True
                break
        if not swapped:
            break
    for row in B:
        c = [int(round(x)) for x in row[:n]]
        if any(c) and max(map(abs, c)) <= max_coef and abs(row[n]) < 1e-1 * max(1, max(map(abs, c))) * n:
            return c
    return None


def mixed_match(v: Decimal, basis: dict, digits: int = 40, max_coef: int = 2000):
    """İki sabitli karma eşleşme: 1/v ya da v, {1, K1, K2} ile rasyonel doğrusal ilişkide mi?
    (Ör. Ramanujan Machine: 64/v = 64ζ(5) + 176ζ(3) − 273.) Dönüş: (biçim, katsayılar) ya da None."""
    names = list(basis)
    for form, y in (("v", v), ("1/v", 1 / v)):
        c = int_relation([y, Decimal(1)] + [basis[k] for k in names], digits, max_coef)
        if c and c[0] and any(c[2:]):
            return form, dict(zip(["y", "1"] + names, c))
    return None


def _is_simple_rational(x: float) -> bool:
    f = Fraction(x).limit_denominator(2000)
    return abs(float(f) - x) < 1e-11 * max(1.0, abs(x))


def _fmt(c, var="n"):
    digs = str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")
    t = [(v, "" if i == 0 else var + (str(i).translate(digs) if i > 1 else "")) for i, v in enumerate(c)]
    s = " + ".join(f"{v}{x}" if x and v != 1 else (x if x else str(v)) for v, x in t if v)
    return (s or "0").replace("+ -", "- ")


CLASSICAL = {"e", "e^2", "pi", "ln2", "ln3", "phi", "sqrt2", "sqrt3"}


def _deg(c) -> int:
    return max((i for i, v in enumerate(c) if v), default=0)


def _pdiv(p, d):
    """Tam sayı katsayılı polinom bölmesi p / d; kalan sıfır ve bölüm tam sayılı değilse None."""
    p = [Fraction(x) for x in p]
    while len(p) > 1 and p[-1] == 0:
        p.pop()
    if len(p) < len(d):
        return None
    q = [Fraction(0)] * (len(p) - len(d) + 1)
    for i in range(len(q) - 1, -1, -1):
        q[i] = p[i + len(d) - 1] / d[-1]
        for j, dj in enumerate(d):
            p[i + j] -= q[i] * dj
    if any(p) or any(x.denominator != 1 for x in q):
        return None
    return tuple(int(x) for x in q)


def reduce_equivalence(a, b):
    """Eşdeğerlik dönüşümünü geri al: c(n) = p·n + r ile a'(n) = c(n)·a(n), b'(n) = c(n)·c(n−1)·b(n) değeri yalnız
    c(0) ile çarpar (Möbius eşdeğeri). (p·n + r) | a ve (p·n + r)(p·n − p + r) | b ise böl; tekrarla."""
    a, b, steps = tuple(a), tuple(b), []
    changed = True
    while changed:
        changed = False
        for pp in (1, 2, 3):
            for r in range(-9, 10):
                if r == 0 or math.gcd(pp, abs(r)) != 1:
                    continue
                qa = _pdiv(a, (r, pp))
                qb = _pdiv(b, _pmul([r, pp], [r - pp, pp])) if qa is not None else None
                if qa is not None and qb is not None and any(qb):
                    a, b = qa, qb
                    steps.append(f"{pp}n{'+' if r > 0 else '-'}{abs(r)}")
                    changed = True
    return a, b, steps


def _known_label(h) -> str:
    """Bilinenlik etiketi (yalnız açık durumlar). Diğerleri literatürde aranmalıdır."""
    ra, rb, steps = reduce_equivalence(h["a"], h["b"])
    if steps:
        inner = _known_label({**h, "a": ra, "b": rb})
        if not inner.startswith("bilinmiyor"):
            return (f"bilinen formun eşdeğerlik dönüşümü (c(n) = {'·'.join(steps)}; indirgenmiş a = {_fmt(ra)}, "
                    f"b = {_fmt(rb)}) — {inner}")
        return f"bilinmiyor (literatür kontrolü gerekli; indirgenmiş a = {_fmt(ra)}, b = {_fmt(rb)})"
    if h["const"] in CLASSICAL and _deg(h["a"]) <= 1 and _deg(h["b"]) <= 2:
        return "büyük olasılıkla bilinen: klasik (Euler/Gauss tipi düşük dereceli sürekli kesir) — sezgisel etiket"
    if h["const"] == "zeta3" and _deg(h["a"]) == 3 and _deg(h["b"]) == 6:
        return "büyük olasılıkla bilinen: Apéry (1979) ζ(3) kesri ve Ramanujan Machine ζ(3) aileleri — kaynakta doğrulanmalı"
    if h["const"] == "catalan" and _deg(h["a"]) == 2 and _deg(h["b"]) == 4:
        return "büyük olasılıkla bilinen: Ramanujan Machine (Raayoni ve ark., Nature 2021) Catalan ailesi — kaynakta doğrulanmalı"
    return "bilinmiyor (literatür kontrolü gerekli)"


def _contains_4_over_pi(params) -> bool:
    R = int(params.get("coef_range", 2))
    if params.get("space") == "symmetric":
        return False
    if params.get("space") == "shifted":  # b = n² ⇔ k = 2, m = 0 (ya da k = 0, c = 1, t = 0 — t ≥ 1 olduğundan yok)
        return R >= 2 and int(params.get("b_scale", 1)) >= 1 and int(params.get("b_max_k", 0)) >= 2
    if params.get("space", "dense") == "sparse":
        return R >= 2 and int(params.get("b_min_degree", 1)) <= 2 <= int(params.get("b_max_degree", 6))
    return R >= 2


def _contains_apery(params) -> bool:
    """Apéry: a(n) = (2n+1)(17·n(n+1) + 5), b(n) = −n⁶ → 6/ζ(3)."""
    return (params.get("space") == "symmetric" and int(params.get("sym_degree", 1)) == 1
            and int(params.get("b_power", 6)) == 6 and int(params.get("q_lead_max", 0)) >= 17
            and int(params.get("q_range", 0)) >= 5 and params.get("constants", "base") != "none")


def _contains_rm_zeta5(params) -> bool:
    """Ramanujan Machine ζ(5): a(n) = (2n+1)(n⁴ + 2n³ + 19n² + 18n + 13), b(n) = −n¹⁰ → 64/(64ζ(5) + 176ζ(3) − 273)."""
    mb = [x.strip() for x in str(params.get("mixed_basis", "")).split(",")]
    scales = str(params.get("b_scales", "-1")).replace(" ", "").split(",")
    return (params.get("space") == "symmetric" and int(params.get("sym_degree", 1)) == 2
            and int(params.get("b_power", 10)) == 10 and int(params.get("q_range", 0)) >= 19
            and "zeta3" in mb and "zeta5" in mb and "-1" in scales and params.get("constants") == "extended")


def _known_label_mixed(h, rel) -> str:
    if set(h["const"].split("+")) == {"zeta3", "zeta5"} and _deg(h["a"]) == 5 and _deg(h["b"]) == 10:
        return ("büyük olasılıkla bilinen: Ramanujan Machine ζ(5) ailesi (ζ(3)+ζ(5) karışımı; Gao 2026 genel teoremi "
                "kapsamında olabilir) — kaynakta doğrulanmalı")
    return "bilinmiyor (literatür kontrolü gerekli)"


def run(params):
    R = int(params.get("coef_range", 2))
    B = int(params.get("mobius_bound", 6))
    depth = int(params.get("depth", 120))
    hp_depth = int(params.get("hp_depth", 1500))
    max_report = int(params.get("max_report", 40))
    getcontext().prec = PREC
    which = params.get("constants", "base")
    consts = constants_extended() if which == "extended" else constants()
    getcontext().prec = PREC
    only = [x.strip() for x in str(params.get("constants_only", "")).split(",") if x.strip()]
    const_ok = all(str(consts[k])[:len(v)] == v for k, v in KNOWN_PREFIX.items())
    if which == "extended":
        const_ok = const_ok and all(str(consts[k])[:len(v)] == v for k, v in KNOWN_PREFIX_EXT.items())

    t0 = time.perf_counter()
    table = mobius_table({k: v for k, v in consts.items() if not only or k in only}, B)
    keys = [r[0] for r in table]
    rng = range(-R, R + 1)
    algebraic = {"sqrt2", "sqrt3", "phi"}
    scanned = convergent = irrational = 0
    hits = {}
    trivial = 0
    mixed_names = [x.strip() for x in str(params.get("mixed_basis", "")).split(",") if x.strip()]
    mixed_f = [float(consts[k]) for k in mixed_names]
    mixed_pre = {}
    # Arama uzayları: "dense" — a, b ikinci dereceden, katsayılar [-R, R];
    # "sparse" — a üçüncü dereceye kadar [-R, R], b(n) = s·n^k (s ∈ [-S, S]∖{0}, 1 ≤ k ≤ kmax) (Apéry/Catalan tipi)
    import itertools
    space = params.get("space", "dense")
    if space == "shifted":
        # b(n) = s·nᵏ·(c·n + t)ᵐ;  t = 0 ya da c·n + t'nin n ≥ 1'de sıfır olduğu durumlar sonlu kesir verir (rasyonel)
        S, kmax, mmax = int(params.get("b_scale", 4)), int(params.get("b_max_k", 4)), int(params.get("b_max_m", 3))
        clin = int(params.get("b_lin", 1))
        tmin, tmax = int(params.get("b_t_min", 1)), int(params.get("b_t_max", 3))
        a_list = list(itertools.product(rng, repeat=int(params.get("a_degree", 2)) + 1))
        bset = set()
        for sc in range(-S, S + 1):
            for k in range(0, kmax + 1):
                for c_ in range(1, clin + 1):
                    for t in range(tmin, tmax + 1):
                        for m in range(0, mmax + 1):
                            if not sc or (m == 0 and k == 0) or (m and t == 0):
                                continue
                            if m and any(c_ * n + t == 0 for n in range(1, 50)):
                                continue
                            if m and math.gcd(c_, t) != 1:
                                continue
                            bset.add(shifted_b(sc, k, c_, t, m))
        max_deg = int(params.get("b_max_total_degree", 6))
        b_list = sorted(b for b in bset if _deg(b) <= max_deg)
    elif space == "symmetric":
        # a(n) = (2n+1)·Q(n(n+1)), Q önde gelen katsayı 1..U, diğerleri [-V, V]; b(n) = s·n^p
        d, U, V = int(params.get("sym_degree", 1)), int(params.get("q_lead_max", 20)), int(params.get("q_range", 8))
        p = int(params.get("b_power", 4 * d + 2))
        scales = [int(x) for x in str(params.get("b_scales", "-1,1,-2,2,-4,4,-8,8,-16,16,-32,32,-64,64")).split(",")]
        a_list = [symmetric_a(tuple(low) + (u,)) for u in range(1, U + 1)
                  for low in itertools.product(range(-V, V + 1), repeat=d)]
        b_list = [tuple([0] * p + [sc]) for sc in scales]
    elif space == "sparse":
        S, kmax = int(params.get("b_scale", 8)), int(params.get("b_max_degree", 6))
        kmin, a_deg = int(params.get("b_min_degree", 1)), int(params.get("a_degree", 3))
        a_list = list(itertools.product(rng, repeat=a_deg + 1))
        b_list = [tuple([0] * k + [sc]) for k in range(kmin, kmax + 1) for sc in range(-S, S + 1) if sc]
    else:
        a_list = list(itertools.product(rng, repeat=3))
        b_list = list(itertools.product(rng, repeat=3))
    for a in a_list:
        if space != "symmetric" and next((v for v in a if v), 1) < 0:
            continue  # a → −a değeri yalnız işaret değiştirir (Möbius'ta zaten var)
        for b in b_list:
            scanned += 1
            r = pcf_float(a, b, depth)
            if r is None or r[1] is None:
                continue
            v, prev = r
            if abs(v - prev) > 1e-9 * max(1.0, abs(v)) or abs(v) > 1e6:
                continue
            convergent += 1
            if _is_simple_rational(v):
                continue
            irrational += 1
            if mixed_names and abs(v - prev) < 1e-13 * max(1.0, abs(v)) and v:
                for form, y in (("1/v", 1 / v), ("v", v)):
                    rel = float_relation([y, 1.0] + mixed_f, scale=1e14, max_coef=int(params.get("mixed_max_coef", 300)))
                    if rel and rel[0] and any(rel[2:]):
                        mixed_pre.setdefault((a, b), form)
                        break
            tol = 1e-9 * max(1.0, abs(v))
            i = bisect.bisect_left(keys, v - tol)
            periodic = not any(a[1:]) and not any(b[1:])
            while i < len(keys) and keys[i] <= v + tol:
                _, name, c = table[i]
                i += 1
                if periodic and name in algebraic:
                    trivial += 1  # periyodik kesir → ikinci dereceden irrasyonel (Euler/Lagrange): bilinen
                    continue
                key = (a, b)  # her kesir için en sade tek temsil
                mcost = sum(map(abs, c))
                if key not in hits or mcost < hits[key]["mcost"]:
                    hits[key] = {"a": a, "b": b, "const": name, "mobius": c, "mcost": mcost,
                                 "cost": sum(map(abs, a + b))}
    t_scan = time.perf_counter() - t0

    # Karma (iki sabitli) eşleşmeler: kayan nokta ön süzgecinden geçenler kesin LLL ile doğrulanır
    mixed_confirmed = []
    for (a, b) in sorted(mixed_pre, key=lambda k: sum(map(abs, k[0] + k[1])))[:int(params.get("mixed_max_verify", 200))]:
        if (a, b) in hits:
            continue
        fr, fr2 = pcf_exact(a, b, hp_depth), pcf_exact(a, b, hp_depth // 2)
        if fr is None or fr2 is None or fr.numerator == 0:
            continue
        x = Decimal(fr.numerator) / Decimal(fr.denominator)
        conv = abs(x - Decimal(fr2.numerator) / Decimal(fr2.denominator))
        conv_digits = int(-conv.log10()) if conv > 0 else PREC
        if conv_digits < 30:
            continue
        m = mixed_match(x, {k: consts[k] for k in mixed_names}, digits=min(40, conv_digits - 5), max_coef=2000)
        if not m:
            continue
        form, rel = m
        y = x if form == "v" else 1 / x
        resid = rel["y"] * y + rel["1"] + sum(rel[k] * consts[k] for k in mixed_names)
        digits = int(-abs(resid).log10()) if resid else PREC
        if digits < 30 or min(digits, conv_digits) < 30:
            continue
        rhs = " + ".join(f"{-rel[k]}·{k}" for k in ["1"] + mixed_names if rel[k]).replace("·1", "").replace("+ -", "- ")
        h = {"a": a, "b": b, "const": "+".join(mixed_names)}
        mixed_confirmed.append({
            "formula": f"a(n) = {_fmt(a)},  b(n) = {_fmt(b)}", "a": list(a), "b": list(b), "const": h["const"],
            "value": f"{rel['y']}·{'v' if form == 'v' else '(1/v)'} = {rhs}", "relation": rel, "form": form,
            "digits_matched": min(digits, conv_digits), "convergence_digits": conv_digits, "evidence_class": "C",
            "novelty": _known_label_mixed(h, rel)})

    # Eşdeğerlik: (c·a, c²·b) değeri c ile ölçekler → yalnız indirgenmiş temsil tutulur
    def _reducible(a, b):
        for c in range(2, 13):
            if all(x % c == 0 for x in a) and all(x % (c * c) == 0 for x in b):
                return True
        return False
    hits = {k: v for k, v in hits.items() if not _reducible(v["a"], v["b"])}

    # Yüksek hassasiyetli doğrulama
    confirmed = []
    for h in sorted(hits.values(), key=lambda h: (h["cost"], h["const"])):
        fr = pcf_exact(h["a"], h["b"], hp_depth)
        fr2 = pcf_exact(h["a"], h["b"], hp_depth // 2)
        if fr is None or fr2 is None:
            continue
        x = Decimal(fr.numerator) / Decimal(fr.denominator)
        x2 = Decimal(fr2.numerator) / Decimal(fr2.denominator)
        K = consts[h["const"]]
        c0, c1, c2, c3 = h["mobius"]
        target = (c0 + c1 * K) / (c2 + c3 * K)
        diff, conv = abs(x - target), abs(x - x2)
        digits = int(-diff.log10()) if diff > 0 else PREC
        conv_digits = int(-conv.log10()) if conv > 0 else PREC
        if digits >= 30:
            confirmed.append({
                "formula": f"a(n) = {_fmt(h['a'])},  b(n) = {_fmt(h['b'])}",
                "a": list(h["a"]), "b": list(h["b"]), "const": h["const"],
                "value": f"({c0} + {c1}·{h['const']}) / ({c2} + {c3}·{h['const']})",
                "digits_matched": digits, "convergence_digits": conv_digits, "evidence_class": "C",
                "novelty": _known_label(h)})
    confirmed += mixed_confirmed
    by_const = {}
    for c in confirmed:
        k = c["const"]
        by_const[k] = by_const.get(k, 0) + 1
    def _trim(v):
        v = list(v)
        while len(v) > 1 and v[-1] == 0:
            v.pop()
        return v
    rediscovered_4_over_pi = any(_trim(c["a"]) == [1, 2] and _trim(c["b"]) == [0, 0, 1] for c in confirmed)
    rediscovered_rm_zeta5 = any(_trim(c["a"]) == [13, 45, 58, 42, 5, 2] and c.get("relation") is not None
                                and c["relation"] in ({"y": 64, "1": 273, "zeta3": -176, "zeta5": -64},
                                                      {"y": -64, "1": -273, "zeta3": 176, "zeta5": 64})
                                for c in confirmed)
    rediscovered_apery = any(_trim(c["a"]) == [5, 27, 51, 34] and _trim(c["b"]) == [0] * 6 + [-1]
                             and "zeta3" in c["value"] for c in confirmed)
    controls = {"4/pi": (_contains_4_over_pi(params), rediscovered_4_over_pi),
                "apery_zeta3": (_contains_apery(params), rediscovered_apery),
                "rm_zeta5_mixed": (_contains_rm_zeta5(params), rediscovered_rm_zeta5)}
    controls_ok = all(found or not required for required, found in controls.values())
    return {"metrics": {"pcfs_scanned": scanned, "convergent": convergent, "irrational_candidates": irrational,
                        "float_matches": len(hits), "confirmed_30_digits": len(confirmed),
                        "trivial_periodic_excluded": trivial,
                        "scan_seconds": round(t_scan, 2), "mobius_table_size": len(table),
                        "unknown_novelty": sum(c["novelty"].startswith("bilinmiyor") for c in confirmed),
                        "constants_verified": const_ok, "rediscovered_4_over_pi": rediscovered_4_over_pi,
                        "constants_count": len(consts), "mixed_prefilter": len(mixed_pre),
                        "mixed_confirmed": len(mixed_confirmed)},
            "controls": {k: {"required": r, "found": f} for k, (r, f) in controls.items()},
            "by_constant": by_const,
            "conjectures": confirmed[:max_report],
            # 4/π kontrolü yalnız arama uzayı onu içeriyorsa zorunlu (dense, R ≥ 2 ya da sparse, R ≥ 2, b'de n² ve |s| ≥ 1)
            "correct": const_ok and controls_ok,
            "notes": f"sabitler 20 basamak doğrulandı={const_ok}; kontroller={ {k: f for k, (r, f) in controls.items() if r} }; "
                     "sınıf C, yenilik kontrolü yapılmadı"}
