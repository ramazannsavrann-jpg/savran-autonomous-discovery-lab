"""Asal eleme algoritmaları karşılaştırması (Mathematical Discovery).
Doğruluk: tüm yöntemler aynı asal sayısını vermeli; küçük limitte bilinen π(x) değerleriyle kontrol."""
import math
import time

KNOWN_PI = {10: 4, 100: 25, 1000: 168, 10_000: 1229, 100_000: 9592, 1_000_000: 78498, 10_000_000: 664579}


def classic(n):
    s = bytearray([1]) * (n + 1)
    s[0:2] = b"\x00\x00"
    for i in range(2, math.isqrt(n) + 1):
        if s[i]:
            s[i * i::i] = bytes(len(range(i * i, n + 1, i)))
    return sum(s)


def odd_only(n):
    if n < 2:
        return 0
    m = (n - 1) // 2  # index i -> 2i+1
    s = bytearray([1]) * (m + 1)
    s[0] = 0
    for i in range(1, (math.isqrt(n) - 1) // 2 + 1):
        if s[i]:
            p = 2 * i + 1
            start = p * p // 2
            s[start::p] = bytes(len(range(start, m + 1, p)))
    return sum(s) + 1


def segmented(n, seg=1 << 16):
    r = math.isqrt(n)
    base = [p for p in range(2, r + 1) if all(p % q for q in range(2, math.isqrt(p) + 1))]
    count = 0
    for lo in range(2, n + 1, seg):
        hi = min(lo + seg - 1, n)
        s = bytearray([1]) * (hi - lo + 1)
        for p in base:
            st = max(p * p, (lo + p - 1) // p * p)
            if st > hi:
                continue
            s[st - lo::p] = bytes(len(range(st - lo, hi - lo + 1, p)))
        count += sum(s)
    return count


METHODS = {"classic": classic, "odd_only": odd_only, "segmented": segmented}


def run(params):
    n = int(params.get("limit", 1_000_000))
    reps = int(params.get("repeats", 3))
    metrics, counts = {}, {}
    for name, f in METHODS.items():
        best = float("inf")
        for _ in range(reps):
            t = time.perf_counter()
            c = f(n)
            best = min(best, time.perf_counter() - t)
        counts[name] = c
        metrics[f"{name}_seconds"] = round(best, 6)
    agree = len(set(counts.values())) == 1
    known_ok = KNOWN_PI.get(n, counts["classic"]) == counts["classic"]
    small_ok = all(classic(k) == v and odd_only(k) == v and segmented(k) == v
                   for k, v in KNOWN_PI.items() if k <= 100_000)
    metrics["prime_count"] = counts["classic"]
    fastest = min(METHODS, key=lambda m: metrics[f"{m}_seconds"])
    metrics["speedup_best_vs_classic"] = round(metrics["classic_seconds"] / metrics[f"{fastest}_seconds"], 3)
    return {"metrics": metrics, "correct": agree and known_ok and small_ok,
            "notes": f"en hızlı: {fastest}; süreler en iyi {reps} tekrar"}
