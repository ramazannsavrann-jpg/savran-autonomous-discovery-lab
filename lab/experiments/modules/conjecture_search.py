"""Sayısal varsayım arama (keşif mekanizması 2) — Ramanujan Machine yaklaşımı, saf Python.

Polinom sürekli kesirler (PCF): değer = a(0) + b(1)/(a(1) + b(2)/(a(2) + …)),
a(n) = a0 + a1·n + a2·n², b(n) = b0 + b1·n + b2·n²  (katsayılar [-R, R]).
Yakınsayan ve rasyonel olmayan her PCF değeri, temel sabitlerin Möbius dönüşümleriyle
(c0 + c1·K)/(c2 + c3·K), |ci| ≤ B karşılaştırılır. Eşleşmeler tam sayı özyinelemesi ve 60 basamaklı
Decimal ile yeniden doğrulanır; eşleşen basamak sayısı raporlanır.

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


def _poly(c, n):
    v = 0
    for coef in reversed(c):
        v = v * n + coef
    return v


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


def _is_simple_rational(x: float) -> bool:
    f = Fraction(x).limit_denominator(2000)
    return abs(float(f) - x) < 1e-11 * max(1.0, abs(x))


def _fmt(c, var="n"):
    sup = {2: "²", 3: "³", 4: "⁴", 5: "⁵", 6: "⁶"}
    t = [(v, "" if i == 0 else var + sup.get(i, "")) for i, v in enumerate(c)]
    s = " + ".join(f"{v}{x}" if x and v != 1 else (x if x else str(v)) for v, x in t if v)
    return (s or "0").replace("+ -", "- ")


CLASSICAL = {"e", "e^2", "pi", "ln2", "ln3", "phi", "sqrt2", "sqrt3"}


def _deg(c) -> int:
    return max((i for i, v in enumerate(c) if v), default=0)


def _known_label(h) -> str:
    """Bilinenlik etiketi (yalnız açık durumlar). Diğerleri literatürde aranmalıdır."""
    if h["const"] in CLASSICAL and _deg(h["a"]) <= 1 and _deg(h["b"]) <= 2:
        return "büyük olasılıkla bilinen: klasik (Euler/Gauss tipi düşük dereceli sürekli kesir) — sezgisel etiket"
    if h["const"] == "catalan" and _deg(h["a"]) == 2 and _deg(h["b"]) == 4:
        return "büyük olasılıkla bilinen: Ramanujan Machine (Raayoni ve ark., Nature 2021) Catalan ailesi — kaynakta doğrulanmalı"
    return "bilinmiyor (literatür kontrolü gerekli)"


def _contains_4_over_pi(params) -> bool:
    R = int(params.get("coef_range", 2))
    if params.get("space", "dense") == "sparse":
        return R >= 2 and int(params.get("b_min_degree", 1)) <= 2 <= int(params.get("b_max_degree", 6))
    return R >= 2


def run(params):
    R = int(params.get("coef_range", 2))
    B = int(params.get("mobius_bound", 6))
    depth = int(params.get("depth", 120))
    hp_depth = int(params.get("hp_depth", 1500))
    max_report = int(params.get("max_report", 40))
    getcontext().prec = PREC
    consts = constants()
    const_ok = all(str(consts[k])[:len(v)] == v for k, v in KNOWN_PREFIX.items())

    t0 = time.perf_counter()
    table = mobius_table(consts, B)
    keys = [r[0] for r in table]
    rng = range(-R, R + 1)
    algebraic = {"sqrt2", "sqrt3", "phi"}
    scanned = convergent = irrational = 0
    hits = {}
    trivial = 0
    # Arama uzayları: "dense" — a, b ikinci dereceden, katsayılar [-R, R];
    # "sparse" — a üçüncü dereceye kadar [-R, R], b(n) = s·n^k (s ∈ [-S, S]∖{0}, 1 ≤ k ≤ kmax) (Apéry/Catalan tipi)
    import itertools
    space = params.get("space", "dense")
    if space == "sparse":
        S, kmax = int(params.get("b_scale", 8)), int(params.get("b_max_degree", 6))
        kmin, a_deg = int(params.get("b_min_degree", 1)), int(params.get("a_degree", 3))
        a_list = list(itertools.product(rng, repeat=a_deg + 1))
        b_list = [tuple([0] * k + [sc]) for k in range(kmin, kmax + 1) for sc in range(-S, S + 1) if sc]
    else:
        a_list = list(itertools.product(rng, repeat=3))
        b_list = list(itertools.product(rng, repeat=3))
    for a in a_list:
        if next((v for v in a if v), 1) < 0:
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
                "a": list(h["a"]), "b": list(h["b"]),
                "value": f"({c0} + {c1}·{h['const']}) / ({c2} + {c3}·{h['const']})",
                "digits_matched": digits, "convergence_digits": conv_digits, "evidence_class": "C",
                "novelty": _known_label(h)})
    by_const = {}
    for c in confirmed:
        k = c["value"].split("·")[1].split(")")[0]
        by_const[k] = by_const.get(k, 0) + 1
    def _trim(v):
        v = list(v)
        while len(v) > 1 and v[-1] == 0:
            v.pop()
        return v
    rediscovered_4_over_pi = any(_trim(c["a"]) == [1, 2] and _trim(c["b"]) == [0, 0, 1] for c in confirmed)
    return {"metrics": {"pcfs_scanned": scanned, "convergent": convergent, "irrational_candidates": irrational,
                        "float_matches": len(hits), "confirmed_30_digits": len(confirmed),
                        "trivial_periodic_excluded": trivial,
                        "scan_seconds": round(t_scan, 2), "mobius_table_size": len(table),
                        "unknown_novelty": sum(c["novelty"].startswith("bilinmiyor") for c in confirmed),
                        "constants_verified": const_ok, "rediscovered_4_over_pi": rediscovered_4_over_pi},
            "by_constant": by_const,
            "conjectures": confirmed[:max_report],
            # 4/π kontrolü yalnız arama uzayı onu içeriyorsa zorunlu (dense, R ≥ 2 ya da sparse, R ≥ 2, b'de n² ve |s| ≥ 1)
            "correct": const_ok and (rediscovered_4_over_pi or not _contains_4_over_pi(params)),
            "notes": f"sabitler 20 basamak doğrulandı={const_ok}; 4/π yeniden bulundu={rediscovered_4_over_pi}; "
                     "sınıf C, yenilik kontrolü yapılmadı"}
