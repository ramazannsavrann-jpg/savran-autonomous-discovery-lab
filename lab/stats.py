"""Tekrarlı ölçüm istatistiği: aynı kod + aynı parametre + aynı ortam (yerel / github-actions) grupları.

Tek ölçüm gürültülüdür; karar için n ≥ 3 ve değişim katsayısı (CV) < %10 aranır. Gerileme uyarısı:
son ölçüm, önceki ölçümlerin ortalamasından 2 standart sapmadan fazla kötüyse.
"""
from __future__ import annotations

import statistics

from lab.config import Lab
from lab.experiments import runner

MIN_N = 3
MAX_CV = 0.10
# Bu metrikler için büyük değer kötüdür (süre). Diğer sayısal metriklerde büyük değer iyidir varsayılır.
LOWER_IS_BETTER_SUFFIXES = ("_seconds", "_s")


def lower_is_better(metric: str) -> bool:
    return metric.endswith(LOWER_IS_BETTER_SUFFIXES)


def summarize(values: list[float]) -> dict:
    n = len(values)
    mean = statistics.fmean(values) if n else None
    sd = statistics.stdev(values) if n >= 2 else None
    cv = (sd / abs(mean)) if (sd is not None and mean) else None
    return {"n": n, "mean": mean, "stdev": sd, "cv": cv, "min": min(values) if n else None,
            "max": max(values) if n else None, "enough": n >= MIN_N, "stable": cv is not None and cv < MAX_CV}


def groups(lab: Lab, name: str) -> list[dict]:
    """Başarılı çalıştırmaları (parmak izi, ortam) gruplarına ayırır ve metrik özetlerini çıkarır."""
    by: dict[tuple, list[dict]] = {}
    for h in runner.history(lab, name):
        if h.get("status") != "ok":
            continue
        env = (h.get("environment") or {}).get("runner", "?")
        by.setdefault((h["fingerprint"], env), []).append(h)
    out = []
    for (fp, env), runs in by.items():
        metrics = {}
        keys = {k for r in runs for k, v in (r.get("metrics") or {}).items()
                if isinstance(v, (int, float)) and not isinstance(v, bool)}
        for k in sorted(keys):
            vals = [r["metrics"][k] for r in runs if isinstance((r.get("metrics") or {}).get(k), (int, float))]
            s = summarize(vals)
            if len(vals) >= MIN_N + 1:
                prev = summarize(vals[:-1])
                last = vals[-1]
                if prev["stdev"]:
                    worse = (last - prev["mean"]) if lower_is_better(k) else (prev["mean"] - last)
                    s["regression"] = worse > 2 * prev["stdev"]
            metrics[k] = s
        out.append({"experiment": name, "fingerprint": fp, "runner": env, "params": runs[-1].get("params"),
                    "runs": len(runs), "last": runs[-1]["started"], "metrics": metrics})
    out.sort(key=lambda g: (-g["runs"], g["runner"]))
    return out


def all_groups(lab: Lab) -> list[dict]:
    return [g for name in lab.config["experiments"]["allowed"] for g in groups(lab, name)]
