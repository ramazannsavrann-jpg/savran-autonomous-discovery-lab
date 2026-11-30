"""Collatz durma süresi rekorları (OEIS A006877) — naif ve önbellekli yöntem karşılaştırması.
Doğruluk: bulunan rekor listesi OEIS'in bilinen başlangıcıyla eşleşmeli."""
import time

A006877 = [1, 2, 3, 6, 7, 9, 18, 25, 27, 54, 73, 97, 129, 171, 231, 313, 327, 649, 703, 871, 1161,
           2223, 2463, 2919, 3711, 6171, 10971, 13255, 17647, 23529, 26623, 34239, 35655, 52527,
           77031, 106239, 142587, 156159, 216367, 230631, 410011, 511935, 626331, 837799]


def steps_naive(n):
    s = 0
    while n != 1:
        n = n // 2 if n % 2 == 0 else 3 * n + 1
        s += 1
    return s


def records(start, stop, f):
    best, out = -1, []
    for n in range(start, stop):
        s = f(n)
        if s > best:
            best, out = s, out + [n]
    return out


def run(params):
    start, stop = int(params.get("start", 1)), int(params.get("stop", 1_000_000))
    naive_stop = min(stop, 300_000)  # naif yöntem yalnız karşılaştırma aralığında
    t = time.perf_counter()
    r_naive = records(start, naive_stop, steps_naive)
    naive_s = time.perf_counter() - t

    cache = [0] * stop
    def steps_cached(n):
        path = []
        m = n
        while m != 1 and (m >= stop or cache[m] == 0):
            path.append(m)
            m = m // 2 if m % 2 == 0 else 3 * m + 1
        base = 0 if m == 1 else cache[m]
        for i, v in enumerate(reversed(path), 1):
            if v < stop:
                cache[v] = base + i
        return base + len(path)
    t = time.perf_counter()
    r_cached = records(start, stop, steps_cached)
    cached_s = time.perf_counter() - t
    # OEIS listesi 837799'da bitiyor; yalnız bilinen aralık karşılaştırılır
    lim = A006877[-1] + 1
    known = [x for x in A006877 if start <= x < min(stop, lim)]
    ok = [x for x in r_cached if x < lim] == known if start == 1 else True
    ok = ok and r_naive == [x for x in r_cached if x < naive_stop]
    return {"metrics": {"records_found": len(r_cached), "largest_record": r_cached[-1] if r_cached else None,
                        "naive_seconds_to_naive_stop": round(naive_s, 4), "cached_seconds_to_stop": round(cached_s, 4),
                        "naive_stop": naive_stop},
            "correct": ok, "notes": "OEIS A006877 ile karşılaştırıldı"}
