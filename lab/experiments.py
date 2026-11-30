"""Deney kayıt defteri ve izin listesi denetimli çalıştırıcı.

Kural: bir deney YALNIZCA hem bu dosyadaki REGISTRY'de tanımlıysa hem de
config/lab.yaml `experiments.allowlist` içinde listeleniyorsa çalışır.
Parametreler yalnızca yapılandırmadan gelir; komut satırından parametre
geçirilemez. Her deney ayrı bir süreçte, yapılandırılmış süre sınırıyla koşar.

Sonuç sınıfı: "B" = gerçek deneyle ölçülmüş (ölçüm, deneyin koştuğu
makineye özgüdür; farklı donanımda sayılar değişir).
"""

from __future__ import annotations

import heapq
import json
import math
import multiprocessing as mp
import platform
import random
import statistics
import time
import traceback
from pathlib import Path
from typing import Any, Callable

from lab import journal
from lab.config import ExperimentSpec, LabConfig


class ExperimentRejected(Exception):
    """İzin listesinde olmayan ya da tanımsız deney."""


def _int_param(params: dict[str, Any], key: str, lo: int, hi: int) -> int:
    v = params.get(key)
    if not isinstance(v, int) or isinstance(v, bool) or not (lo <= v <= hi):
        raise ValueError(f"Parametre {key}={v!r} geçersiz; {lo}..{hi} aralığında tam sayı olmalı.")
    return v


def _timed(fn: Callable[[], Any], repeats: int) -> tuple[float, Any]:
    best = math.inf
    out = None
    for _ in range(repeats):
        t0 = time.perf_counter()
        out = fn()
        best = min(best, time.perf_counter() - t0)
    return best, out


# ---------------------------------------------------------------- deneyler

def _merge_sort(a: list[int]) -> list[int]:
    if len(a) <= 32:
        b = a[:]
        for i in range(1, len(b)):  # küçük parçalarda eklemeli sıralama
            x = b[i]
            j = i - 1
            while j >= 0 and b[j] > x:
                b[j + 1] = b[j]
                j -= 1
            b[j + 1] = x
        return b
    mid = len(a) // 2
    left, right = _merge_sort(a[:mid]), _merge_sort(a[mid:])
    out: list[int] = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            out.append(left[i]); i += 1
        else:
            out.append(right[j]); j += 1
    out.extend(left[i:]); out.extend(right[j:])
    return out


def _heap_sort(a: list[int]) -> list[int]:
    h = a[:]
    heapq.heapify(h)
    return [heapq.heappop(h) for _ in range(len(h))]


def sorting_benchmark(params: dict[str, Any]) -> dict[str, Any]:
    sizes = params.get("sizes")
    if not isinstance(sizes, list) or not sizes or not all(
            isinstance(s, int) and 1 <= s <= 200_000 for s in sizes):
        raise ValueError("sizes 1..200000 arası tam sayılardan oluşan boş olmayan liste olmalı.")
    repeats = _int_param(params, "repeats", 1, 10)
    rng = random.Random(_int_param(params, "seed", 0, 2**31))
    algos = {"builtin_timsort": sorted, "hybrid_merge": _merge_sort, "heap": _heap_sort}
    rows = []
    for n in sizes:
        data = [rng.randint(0, 10 * n) for _ in range(n)]
        expected = sorted(data)
        for name, fn in algos.items():
            secs, out = _timed(lambda: fn(data), repeats)
            rows.append({"n": n, "algorithm": name, "best_seconds": round(secs, 6),
                         "correct": out == expected})
    fastest = {}
    for n in sizes:
        cand = [r for r in rows if r["n"] == n]
        fastest[str(n)] = min(cand, key=lambda r: r["best_seconds"])["algorithm"]
    return {"rows": rows, "fastest_by_n": fastest,
            "all_correct": all(r["correct"] for r in rows)}


def monte_carlo_pi(params: dict[str, Any]) -> dict[str, Any]:
    samples = _int_param(params, "samples", 1_000, 2_000_000)
    trials = _int_param(params, "trials", 2, 100)
    rng = random.Random(_int_param(params, "seed", 0, 2**31))

    def plain() -> float:
        hit = 0
        for _ in range(samples):
            x, y = rng.random(), rng.random()
            hit += x * x + y * y <= 1.0
        return 4.0 * hit / samples

    def crude_integral() -> float:
        # Adil taban: antitetik/tabakalı ile AYNI integrand, bağımsız örnekler.
        s = 0.0
        for _ in range(samples):
            u = rng.random()
            s += math.sqrt(1 - u * u)
        return 4.0 * s / samples

    def antithetic() -> float:
        # f(x) = 4*sqrt(1-x^2) integrali = pi; (u, 1-u) çiftleri varyansı düşürür.
        half = samples // 2
        s = 0.0
        for _ in range(half):
            u = rng.random()
            s += math.sqrt(1 - u * u) + math.sqrt(1 - (1 - u) ** 2)
        return 4.0 * s / (2 * half)

    def stratified() -> float:
        # [0,1) aralığı `samples` eşit tabakaya bölünür, her tabakada 1 örnek.
        s = 0.0
        for k in range(samples):
            u = (k + rng.random()) / samples
            s += math.sqrt(1 - u * u)
        return 4.0 * s / samples

    methods = {"plain_hit_or_miss": plain, "crude_integral": crude_integral,
               "antithetic": antithetic, "stratified": stratified}
    summary = {}
    for name, fn in methods.items():
        t0 = time.perf_counter()
        est = [fn() for _ in range(trials)]
        secs = time.perf_counter() - t0
        errs = [abs(e - math.pi) for e in est]
        summary[name] = {
            "mean_estimate": statistics.fmean(est),
            "std_dev": statistics.stdev(est),
            "mean_abs_error": statistics.fmean(errs),
            "seconds_total": round(secs, 4),
        }
    # Varyans azaltma oranı, aynı integrand üzerindeki kaba MC'ye göre hesaplanır.
    base = summary["crude_integral"]["std_dev"] ** 2
    for name in summary:
        var = summary[name]["std_dev"] ** 2
        summary[name]["variance_reduction_vs_crude"] = (base / var) if var > 0 else None
    best = min(summary, key=lambda k: summary[k]["mean_abs_error"])
    return {"samples": samples, "trials": trials, "methods": summary, "best_method": best}


def _sieve_plain(n: int) -> int:
    is_p = [True] * (n + 1)
    is_p[0] = is_p[1] = False
    for i in range(2, int(n ** 0.5) + 1):
        if is_p[i]:
            for j in range(i * i, n + 1, i):
                is_p[j] = False
    return sum(is_p)


def _sieve_odd(n: int) -> int:
    if n < 2:
        return 0
    size = (n - 1) // 2  # 3,5,7,... indeks i -> 2i+3
    is_p = [True] * size
    for i in range(size):
        p = 2 * i + 3
        if p * p > n:
            break
        if is_p[i]:
            for j in range((p * p - 3) // 2, size, p):
                is_p[j] = False
    return 1 + sum(is_p)


def _sieve_bytearray(n: int) -> int:
    s = bytearray([1]) * (n + 1)
    s[0:2] = b"\x00\x00"
    for i in range(2, int(n ** 0.5) + 1):
        if s[i]:
            s[i * i::i] = bytes(len(range(i * i, n + 1, i)))
    return sum(s)


KNOWN_PRIME_COUNTS = {10: 4, 100: 25, 1_000: 168, 10_000: 1_229, 100_000: 9_592,
                      1_000_000: 78_498, 10_000_000: 664_579}


def prime_sieve(params: dict[str, Any]) -> dict[str, Any]:
    limit = _int_param(params, "limit", 10, 10_000_000)
    repeats = _int_param(params, "repeats", 1, 10)
    rows = []
    for name, fn in {"plain": _sieve_plain, "odd_only": _sieve_odd,
                     "bytearray_slice": _sieve_bytearray}.items():
        secs, count = _timed(lambda: fn(limit), repeats)
        rows.append({"variant": name, "best_seconds": round(secs, 6), "prime_count": count})
    counts = {r["prime_count"] for r in rows}
    known = KNOWN_PRIME_COUNTS.get(limit)
    plain_t = rows[0]["best_seconds"]
    for r in rows:
        r["speedup_vs_plain"] = round(plain_t / r["best_seconds"], 3) if r["best_seconds"] else None
    return {"limit": limit, "rows": rows, "variants_agree": len(counts) == 1,
            "matches_known_value": (known is None) or counts == {known},
            "known_value": known}


REGISTRY: dict[str, Callable[[dict[str, Any]], dict[str, Any]]] = {
    "sorting_benchmark": sorting_benchmark,
    "monte_carlo_pi": monte_carlo_pi,
    "prime_sieve": prime_sieve,
}


# ---------------------------------------------------------------- çalıştırıcı

def resolve(cfg: LabConfig, exp_id: str) -> ExperimentSpec:
    if exp_id not in cfg.experiments:
        raise ExperimentRejected(
            f"'{exp_id}' config/lab.yaml izin listesinde yok. İzinli: {sorted(cfg.experiments)}")
    if exp_id not in REGISTRY:
        raise ExperimentRejected(f"'{exp_id}' izin listesinde ama kodda tanımlı değil.")
    return cfg.experiments[exp_id]


def _child(exp_id: str, params: dict[str, Any], q: Any) -> None:
    try:
        q.put(("ok", REGISTRY[exp_id](params)))
    except Exception as exc:  # noqa: BLE001 — hata ebeveyne raporlanır
        q.put(("failed", {"error": f"{type(exc).__name__}: {exc}",
                          "traceback": traceback.format_exc(limit=5)}))


def _environment() -> dict[str, str]:
    return {"python": platform.python_version(), "platform": platform.platform(),
            "machine": platform.machine(), "processor": platform.processor() or "bilinmiyor"}


def run(cfg: LabConfig, exp_id: str, data_dir: Path,
        timeout_override: int | None = None) -> dict[str, Any]:
    """Deneyi çalıştırır, sonucu data/experiments/<id>/ altına yazar, günlüğe ekler."""
    try:
        spec = resolve(cfg, exp_id)
    except ExperimentRejected as exc:
        journal.append(data_dir, "experiment", exp_id, "rejected", {"error": str(exc)})
        raise

    timeout = spec.timeout_seconds
    if timeout_override is not None:  # yalnızca daha kısa süreye izin
        timeout = max(1, min(timeout, timeout_override))

    ctx = mp.get_context("spawn")
    q = ctx.Queue()
    proc = ctx.Process(target=_child, args=(exp_id, dict(spec.params), q), daemon=True)
    started = journal.utcnow()
    t0 = time.perf_counter()
    proc.start()
    status, payload = "timeout", {"error": f"{timeout} sn süre sınırı aşıldı"}
    try:
        status, payload = q.get(timeout=timeout)
    except Exception:  # queue.Empty
        pass
    finally:
        proc.join(timeout=5)
        if proc.is_alive():
            proc.terminate()
            proc.join(timeout=5)
    wall = time.perf_counter() - t0

    record = {
        "experiment": exp_id,
        "description": spec.description,
        "status": status,
        "evidence_class": "B" if status == "ok" else None,
        "evidence_note": "Gerçek ölçüm; sayılar deneyin koştuğu makineye özgüdür.",
        "started_utc": started.isoformat(timespec="seconds"),
        "wall_seconds": round(wall, 3),
        "timeout_seconds": timeout,
        "params": spec.params,
        "environment": _environment(),
        "result" if status == "ok" else "error": payload,
    }
    out_dir = data_dir / "experiments" / exp_id
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / f"{started.strftime('%Y%m%dT%H%M%SZ')}.json"
    out_file.write_text(json.dumps(record, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
                        encoding="utf-8")
    journal.append(data_dir, "experiment", exp_id, status,
                   {"file": str(out_file.relative_to(data_dir)), "wall_seconds": record["wall_seconds"],
                    **({"headline": headline(exp_id, payload)} if status == "ok" else
                       {"error": payload.get("error", "")})},
                   when=started)
    record["file"] = str(out_file)
    return record


def headline(exp_id: str, result: dict[str, Any]) -> str:
    """Rapor için tek satırlık özet."""
    try:
        if exp_id == "sorting_benchmark":
            return (f"en hızlı (n'e göre): {result['fastest_by_n']}; "
                    f"doğruluk: {'tamam' if result['all_correct'] else 'HATA'}")
        if exp_id == "monte_carlo_pi":
            m = result["methods"]
            vr = {k: (f"{v['variance_reduction_vs_crude']:.3g}"
                      if v['variance_reduction_vs_crude'] else "-") for k, v in m.items()}
            return f"en iyi: {result['best_method']}; varyans oranı (kaba MC=1): {vr}"
        if exp_id == "prime_sieve":
            sp = {r["variant"]: r["speedup_vs_plain"] for r in result["rows"]}
            return (f"hızlanma (düz=1): {sp}; bilinen değerle uyum: "
                    f"{'evet' if result['matches_known_value'] else 'HAYIR'}")
    except (KeyError, TypeError):
        pass
    return "özet üretilemedi"
