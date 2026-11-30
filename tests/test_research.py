import json
from datetime import datetime, timezone

import pytest

from lab import journal, research
from lab.config import load_config

NOW = datetime(2026, 11, 30, 4, 17, tzinfo=timezone.utc)


def test_parse_atom(sample_atom):
    papers = research.parse_atom(sample_atom)
    assert [p["id"] for p in papers] == ["2611.00001v1", "2611.00002v2"]
    assert papers[0]["title"] == "A Faster Algorithm for Sparse Matrix Multiplication"
    assert papers[0]["authors"] == ["Ada Lovelace", "Alan Turing"]
    assert papers[0]["url"] == "https://arxiv.org/abs/2611.00001v1"


def test_score_prefers_keywords(sample_atom):
    cfg = load_config()
    a, b = research.parse_atom(sample_atom)
    assert research.score(a, cfg.keywords) > research.score(b, cfg.keywords) == 0


def test_build_url_is_arxiv_only():
    url = research.build_url("cat:cs.DS", 5)
    assert url.startswith("https://export.arxiv.org/api/query?")
    assert "max_results=5" in url
    with pytest.raises(ValueError):
        research.http_fetch("https://example.com/")


def test_real_fetch_is_blocked_in_tests():
    # Ağ engeli çalışıyor mu? (conftest) — gerçek istek atılamamalı.
    from conftest import NetworkBlocked

    with pytest.raises(NetworkBlocked):
        research.http_fetch(research.build_url("cat:cs.DS", 1), timeout=2)


def test_run_daily_writes_files_and_dedups(tmp_path, sample_atom):
    cfg = load_config()
    calls, sleeps = [], []

    def fake_fetch(url):
        calls.append(url)
        return sample_atom

    out = research.run_daily(cfg, tmp_path, fetch=fake_fetch, now=NOW, sleep=sleeps.append)
    assert len(calls) == len(cfg.queries)
    assert sleeps == [cfg.request_delay_seconds] * (len(cfg.queries) - 1)
    assert out["new_count"] == 2  # aynı makaleler diğer sorgularda tekrar sayılmaz
    assert (tmp_path / "research" / "2026-11-30.json").is_file()
    md = (tmp_path / "research" / "2026-11-30.md").read_text(encoding="utf-8")
    assert "Faster Algorithm" in md and "sınıf E" in md

    out2 = research.run_daily(cfg, tmp_path, fetch=fake_fetch, now=NOW, sleep=lambda s: None)
    assert out2["new_count"] == 0
    assert [e["status"] for e in journal.read(tmp_path)] == ["ok", "ok"]


def test_run_daily_partial_and_total_failure(tmp_path, sample_atom):
    cfg = load_config()
    n = {"i": 0}

    def flaky(url):
        n["i"] += 1
        if n["i"] == 1:
            raise TimeoutError("zaman aşımı")
        return sample_atom

    out = research.run_daily(cfg, tmp_path, fetch=flaky, now=NOW, sleep=lambda s: None)
    assert len(out["failures"]) == 1 and out["new_count"] == 2

    def broken(url):
        return b"<not-xml"

    out = research.run_daily(cfg, tmp_path / "b", fetch=broken, now=NOW, sleep=lambda s: None)
    assert len(out["failures"]) == len(cfg.queries)
    assert list(journal.read(tmp_path / "b"))[-1]["status"] == "failed"


def test_dry_run_writes_nothing(tmp_path):
    cfg = load_config()

    def must_not_fetch(url):
        raise AssertionError("dry-run istek atmamalı")

    out = research.run_daily(cfg, tmp_path, fetch=must_not_fetch, now=NOW, dry_run=True)
    assert len(out["failures"]) == len(cfg.queries)
    assert not any(tmp_path.iterdir())


def test_corrupt_seen_file_is_tolerated(tmp_path, sample_atom):
    (tmp_path / "research").mkdir()
    (tmp_path / "research" / "seen.json").write_text("{bozuk", encoding="utf-8")
    out = research.run_daily(load_config(), tmp_path, fetch=lambda u: sample_atom, now=NOW,
                             sleep=lambda s: None)
    assert out["new_count"] == 2
    assert json.loads((tmp_path / "research" / "seen.json").read_text())
