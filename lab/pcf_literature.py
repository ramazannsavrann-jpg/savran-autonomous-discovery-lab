"""Polinom sürekli kesir (PCF) literatür kontrolü — bulunan formül bilinen bir kesrin kuyruğu mu?

Kaynak dizin: H. Cohen, "Continued Fractions of Polynomial Type: Theory and Encyclopedic Dictionary",
arXiv:2607.06581v2 (2026). Sözlükteki Pari/GP girdileri ([değer, [a0, A(n)], [b0, B(n)]]) metinden çıkarılıp
`research/literature/cohen-2026-pcf-index.json` dosyasına yalnız polinom çiftleri olarak yazılır (PDF repoya girmez,
metin çalıştırılmaz: polinomlar kendi küçük ayrıştırıcımızla okunur, `eval` yok).

Gösterim: Cohen  S = A0 + B0/(A(1) + B(1)/(A(2) + …)),  bu laboratuvar  v = a(0) + b(1)/(a(1) + b(2)/(…)).
Kuyruk eşlemesi: a(n) = A(n+1), b(n) = B(n). İki kesrin kuyruğu (n → n+s kaydırma, işaret, (c·a, c²·b) ölçek ve
c(n) = p·n + r eşdeğerlik dönüşümü sonrası) aynıysa değerleri Möbius dönüşümüyle bağlıdır → "bilinen".
Eşleşme yoksa bu yalnız "bu sözlükte yok" demektir, yenilik kanıtı değildir (sınıf E kalır).
"""
from __future__ import annotations

import json
import math
import re
from fractions import Fraction
from pathlib import Path

INDEX = Path("research") / "literature" / "cohen-2026-pcf-index.json"
SOURCE = "H. Cohen, Continued Fractions of Polynomial Type: Theory and Encyclopedic Dictionary, arXiv:2607.06581v2"


# --- küçük, güvenli polinom ayrıştırıcı (yalnız n, tam sayı, + - * / ^ ve parantez) ---------------------------
def _padd(p, q):
    n = max(len(p), len(q))
    return [(p[i] if i < len(p) else 0) + (q[i] if i < len(q) else 0) for i in range(n)]


def _pmul(p, q):
    out = [Fraction(0)] * (len(p) + len(q) - 1)
    for i, x in enumerate(p):
        for j, y in enumerate(q):
            out[i + j] += x * y
    return out


PARAMS = "kuv"  # sözlükteki parametreli aileler (k, u, v) küçük tam sayılarla örneklenir
# İşlev sözlüğü girdileri ([(z)->exp(z), …], [(a,z)->…]) değişkenleri bu ızgarayla örneklenir (yükleme anında)
GRID_Z = ["1", "-1", "2", "-2", "1/2", "-1/2", "3", "4", "1/4", "-1/4"]
GRID_P = ["0", "1", "2", "3", "1/2", "3/2", "-1/2", "1/3", "2/3", "1/4", "3/4", "4", "5", "-1", "5/2"]


def parse_poly(s: str, env: dict | None = None) -> list[Fraction]:
    s = s.replace(" ", "")
    for name, val in sorted((env or {}).items(), key=lambda kv: -len(kv[0])):
        s = re.sub(rf"(?<![a-z]){name}(?![a-z])", f"({val})", s)
    toks = re.findall(r"\d+|[n()+\-*/^]", s)
    if "".join(toks) != s:
        raise ValueError(f"desteklenmeyen ifade: {s!r}")
    pos = 0

    def peek():
        return toks[pos] if pos < len(toks) else None

    def take():
        nonlocal pos
        pos += 1
        return toks[pos - 1]

    def atom():
        t = take()
        if t == "(":
            v = expr()
            if take() != ")":
                raise ValueError("parantez")
            return v
        if t == "n":
            return [Fraction(0), Fraction(1)]
        if t == "-":
            return [-x for x in factor()]
        if t is not None and t.isdigit():
            return [Fraction(int(t))]
        raise ValueError(f"beklenmeyen {t!r}")

    def factor():
        v = atom()
        while peek() == "^":
            take()
            k = int(take())
            if k > 40:
                raise ValueError("üs çok büyük")
            r = [Fraction(1)]
            for _ in range(k):
                r = _pmul(r, v)
            v = r
        return v

    def term():
        v = factor()
        while peek() in ("*", "/"):
            op = take()
            w = factor()
            if op == "*":
                v = _pmul(v, w)
            else:
                if len([x for x in w if x]) != 1 or w[0] == 0 or len(w) != 1:
                    raise ValueError("yalnız sabite bölme")
                v = [x / w[0] for x in v]
        return v

    def expr():
        v = term()
        while peek() in ("+", "-"):
            op = take()
            w = term()
            v = _padd(v, w if op == "+" else [-x for x in w])
        return v

    out = expr()
    if pos != len(toks):
        raise ValueError("artık simge")
    while len(out) > 1 and out[-1] == 0:
        out.pop()
    return out


def shift(p, s: int):
    """p(n + s) katsayıları."""
    out = [Fraction(0)]
    for c in reversed(p):  # Horner: out = out·(n + s) + c
        out = _padd(_pmul(out, [Fraction(s), Fraction(1)]), [Fraction(c)])
    while len(out) > 1 and out[-1] == 0:
        out.pop()
    return out


def _canon(a, b):
    """Ölçek/işaret normal biçimi: a'yı tam sayı ilkel yap (c), b'yi c² ile ölçekle; a'nın baş katsayısı > 0."""
    a = [Fraction(x) for x in a]
    b = [Fraction(x) for x in b]
    while len(a) > 1 and a[-1] == 0:
        a.pop()
    while len(b) > 1 and b[-1] == 0:
        b.pop()
    den = math.lcm(*[x.denominator for x in a]) or 1
    a = [x * den for x in a]
    b = [x * den * den for x in b]
    g = math.gcd(*[int(x) for x in a]) or 1
    a = [x / g for x in a]
    b = [x / (g * g) for x in b]
    if a[-1] < 0:
        a = [-x for x in a]
    return tuple(a), tuple(b)


def _reduce(a, b):
    from lab.experiments.modules.conjecture_search import reduce_equivalence
    a, b = _canon(a, b)
    if all(x.denominator == 1 for x in a + b):
        ra, rb, _ = reduce_equivalence(tuple(int(x) for x in a), tuple(int(x) for x in b))
        return _canon(ra, rb)
    return a, b


def key(a, b) -> str:
    a, b = _reduce(a, b)
    return json.dumps([[str(x) for x in a], [str(x) for x in b]])


# --- dizin oluşturma ----------------------------------------------------------------------------------------
def _split_top(s: str) -> list[str]:
    parts, depth, cur = [], 0, ""
    for ch in s:
        if ch == "[" or ch == "(":
            depth += 1
        elif ch == "]" or ch == ")":
            depth -= 1
        if ch == "," and depth == 0:
            parts.append(cur)
            cur = ""
        else:
            cur += ch
    parts.append(cur)
    return parts


def _tail(comp: str) -> str | None:
    """Bileşenin genel terimi: düz polinom ya da [istisnalar…, P(n)] listesinin sonu. Periyot 2 ([[…]]) → None."""
    comp = comp.strip()
    if comp.startswith("[["):
        return None
    if comp.startswith("["):
        return _split_top(comp[1:-1])[-1]
    return comp


def _envs(expr: str, fvars: list[str] | None = None):
    import itertools
    names = [c for c in PARAMS if re.search(rf"(?<![a-z]){c}(?![a-z])", expr)]
    fvars = [v for v in (fvars or []) if v not in names]
    grids = [[str(i) for i in range(4)] for _ in names]
    small = len(fvars) > 2
    for v in fvars:
        grids.append(GRID_Z if v == "z" else (GRID_P[:5] if small else GRID_P))
    for vals in itertools.product(*grids):
        yield dict(zip(names + fvars, vals))


def build_index(text: str) -> dict:
    """pdftotext çıktısından period-1 girdileri çıkarır (parametreli aileler k, u, v ∈ {0..3} ile örneklenir)."""
    entries, skipped = [], 0
    lines, buf = [], ""
    for raw in text.splitlines():  # girdiler satır sonlarında bölünebilir: köşeli parantez dengesine göre birleştir
        t = raw.strip()
        if not buf and not re.match(r"^\[\([a-z,]*\)->", t):
            continue
        buf += t
        if buf.count("[") - buf.count("]") <= 0 or len(buf) > 800:
            lines.append(buf)
            buf = ""
    for line in lines:
        m = re.match(r"^\[\(([a-z,]*)\)->", line)
        if not (m and line.endswith("]")):
            skipped += 1
            continue
        fvars = [v for v in m.group(1).split(",") if v]
        parts = _split_top(line[m.end():-1])
        if len(parts) != 3:
            skipped += 1
            continue
        A, B = _tail(parts[1]), _tail(parts[2])
        if A is None or B is None:
            skipped += 1
            continue
        ok = False
        for env in _envs(A + " " + B, fvars):  # ayrıştırılabilirlik denetimi (ilk geçerli örnek yeter)
            try:
                parse_poly(A, env), parse_poly(B, env)
            except (ValueError, ZeroDivisionError):
                continue
            ok = True
            break
        if ok:
            entries.append({"value": (f"({','.join(fvars)})->" if fvars else "") + parts[0], "A": A, "B": B,
                            "vars": fvars})
        skipped += not ok
    return {"source": SOURCE, "entries": entries, "skipped": skipped}


def _variants(a, b, max_shift: int = 4):
    for s in range(-max_shift, max_shift + 1):
        yield s, key(shift(a, s), shift(b, s))


def lookup(index: dict, a, b, max_shift: int = 4) -> list[dict]:
    """Kuyruğu aynı olan sözlük girdileri (kaydırma s ile)."""
    table = index.get("_keys")
    if table is None:
        table = {}
        for e in index["entries"]:
            for env in _envs(e["A"] + " " + e["B"], e.get("vars")):
                try:
                    A, B = parse_poly(e["A"], env), parse_poly(e["B"], env)
                except (ValueError, ZeroDivisionError):
                    continue
                if len(A) == 1 and len(B) == 1:
                    continue  # periyodik (sabit) kesir: cebirsel, ilgisiz
                if not any(B):
                    continue
                table.setdefault(key(shift(A, 1), B), []).append({**e, "params": env})
        index["_keys"] = table
    out = []
    for s, k in _variants([Fraction(x) for x in a], [Fraction(x) for x in b], max_shift):
        for e in table.get(k, []):
            out.append({"value": e["value"], "A": e["A"], "B": e["B"], "params": e.get("params") or {}, "shift": s})
    return out


_LOADED: dict[str, dict] = {}


def load(root: Path) -> dict | None:
    p = root / INDEX
    if not p.exists():
        return None
    if str(p) not in _LOADED:  # eşleme tablosu kurulumu ~20 sn; süreç içinde bir kez
        _LOADED[str(p)] = json.loads(p.read_text(encoding="utf-8"))
    return _LOADED[str(p)]


def annotate(root: Path, conjectures: list[dict]) -> dict:
    """Varsayım listesine `literature` alanı ekler; özet döndürür."""
    idx = load(root)
    if idx is None:
        return {"error": "dizin yok", "checked": 0}
    found = 0
    for c in conjectures:
        hits = lookup(idx, c["a"], c["b"])
        c["literature"] = ({"status": "bilinen (sözlükte kuyruk eşleşmesi)", "source": SOURCE,
                            "matches": hits[:3]} if hits else
                           {"status": "sözlükte yok (yenilik kanıtı değil)", "source": SOURCE})
        found += bool(hits)
    return {"checked": len(conjectures), "known_in_dictionary": found, "entries": len(idx["entries"])}
