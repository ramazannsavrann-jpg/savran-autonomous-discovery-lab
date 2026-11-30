import json

import pytest

from lab import experiments, journal
from lab.config import load_config


def test_sorting_benchmark_correct():
    r = experiments.sorting_benchmark({"sizes": [10, 500], "repeats": 1, "seed": 1})
    assert r["all_correct"] is True
    assert set(r["fastest_by_n"]) == {"10", "500"}


def test_monte_carlo_pi_estimates_and_variance_reduction():
    r = experiments.monte_carlo_pi({"samples": 2000, "trials": 5, "seed": 3})
    for m in r["methods"].values():
        assert abs(m["mean_estimate"] - 3.14159) < 0.2
    # Tabakalı örnekleme kaba MC'den belirgin şekilde düşük varyanslı olmalı.
    assert r["methods"]["stratified"]["variance_reduction_vs_crude"] > 10


@pytest.mark.parametrize("n", [10, 100, 1000, 10000])
def test_prime_sieve_variants_match_known(n):
    r = experiments.prime_sieve({"limit": n, "repeats": 1})
    assert r["variants_agree"] and r["matches_known_value"]


@pytest.mark.parametrize("fn, params", [
    (experiments.prime_sieve, {"limit": 10**9, "repeats": 1}),
    (experiments.prime_sieve, {"limit": 100, "repeats": True}),
    (experiments.sorting_benchmark, {"sizes": [10**7], "repeats": 1, "seed": 1}),
    (experiments.monte_carlo_pi, {"samples": 10, "trials": 5, "seed": 1}),
])
def test_param_bounds_enforced(fn, params):
    with pytest.raises(ValueError):
        fn(params)


def test_run_rejects_non_allowlisted(tmp_path):
    cfg = load_config()
    with pytest.raises(experiments.ExperimentRejected, match="izin listesinde yok"):
        experiments.run(cfg, "os_system", tmp_path)
    entries = list(journal.read(tmp_path))
    assert entries[-1]["status"] == "rejected"


def test_run_rejects_allowlisted_but_unregistered(make_config, tmp_path):
    def add(raw):
        raw["experiments"]["allowlist"]["ghost"] = {"timeout_seconds": 5, "params": {}}
    cfg, _ = make_config(add)
    with pytest.raises(experiments.ExperimentRejected, match="kodda tanımlı değil"):
        experiments.run(cfg, "ghost", tmp_path)


def test_run_writes_result_and_journal(make_config, tmp_path):
    def small(raw):
        raw["experiments"]["allowlist"]["prime_sieve"]["params"] = {"limit": 1000, "repeats": 1}
    cfg, _ = make_config(small)
    data = tmp_path / "data"
    rec = experiments.run(cfg, "prime_sieve", data)
    assert rec["status"] == "ok" and rec["evidence_class"] == "B"
    saved = json.loads(open(rec["file"], encoding="utf-8").read())
    assert saved["result"]["rows"][0]["prime_count"] == 168
    e = list(journal.read(data))[-1]
    assert e["kind"] == "experiment" and e["status"] == "ok" and "headline" in e["detail"]


def test_run_timeout_is_recorded(make_config, tmp_path):
    def slow(raw):
        raw["experiments"]["allowlist"]["monte_carlo_pi"]["params"] = {
            "samples": 2_000_000, "trials": 100, "seed": 1}
    cfg, _ = make_config(slow)
    rec = experiments.run(cfg, "monte_carlo_pi", tmp_path, timeout_override=1)
    assert rec["status"] == "timeout"
    assert rec["wall_seconds"] < 30
    assert list(journal.read(tmp_path))[-1]["status"] == "timeout"


def test_run_failure_is_recorded(make_config, tmp_path):
    def bad(raw):
        raw["experiments"]["allowlist"]["prime_sieve"]["params"] = {"limit": -5, "repeats": 1}
    cfg, _ = make_config(bad)
    rec = experiments.run(cfg, "prime_sieve", tmp_path)
    assert rec["status"] == "failed"
    assert "ValueError" in rec["error"]["error"]


def test_timeout_override_cannot_extend(make_config, tmp_path):
    def small(raw):
        raw["experiments"]["allowlist"]["prime_sieve"]["params"] = {"limit": 100, "repeats": 1}
    cfg, _ = make_config(small)
    rec = experiments.run(cfg, "prime_sieve", tmp_path, timeout_override=9999)
    assert rec["timeout_seconds"] == cfg.experiments["prime_sieve"].timeout_seconds
