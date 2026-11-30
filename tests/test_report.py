import json
from datetime import datetime, timezone

import pytest

from lab import journal, report


def ts(*a):
    return datetime(*a, tzinfo=timezone.utc)


def test_parse_week_and_labels():
    assert report.parse_week("2026-W48") == (ts(2026, 11, 23).date(), ts(2026, 11, 29).date())
    assert report.current_week(ts(2026, 11, 30)) == "2026-W49"
    assert report.current_week(ts(2026, 11, 30), previous=True) == "2026-W48"
    assert report.current_week(ts(2027, 1, 1)) == "2026-W53"
    for bad in ["2026-48", "W48", "2026-W99", ""]:
        with pytest.raises(ValueError):
            report.parse_week(bad)


def _seed(data):
    journal.append(data, "experiment", "prime_sieve", "ok",
                   {"headline": "hızlanma | test"}, when=ts(2026, 11, 24, 3))
    journal.append(data, "experiment", "prime_sieve", "ok",
                   {"headline": "son çalıştırma"}, when=ts(2026, 11, 26, 3))
    journal.append(data, "experiment", "monte_carlo_pi", "timeout",
                   {"error": "120 sn süre sınırı aşıldı"}, when=ts(2026, 11, 25, 3))
    journal.append(data, "research", "2026-11-25", "failed",
                   {"failed_queries": ["algorithms"]}, when=ts(2026, 11, 25, 4))
    # hafta dışı kayıt
    journal.append(data, "experiment", "sorting_benchmark", "ok", {}, when=ts(2026, 11, 30, 3))
    (data / "research").mkdir(parents=True, exist_ok=True)
    (data / "research" / "2026-11-25.json").write_text(json.dumps({"papers": [
        {"id": "1", "title": "Düşük puan", "url": "u1", "score": 1, "query_id": "q"},
        {"id": "2", "title": "Yüksek puan", "url": "u2", "score": 5, "query_id": "q"},
    ]}), encoding="utf-8")
    (data / "research" / "2026-11-26.json").write_text("{bozuk", encoding="utf-8")


def test_collect_filters_by_week(tmp_path):
    _seed(tmp_path)
    c = report.collect(tmp_path, "2026-W48")
    ids = [e["id"] for e in c["entries"]]
    assert "sorting_benchmark" not in ids
    assert c["research_days"] == ["2026-11-25"]
    assert [p["id"] for p in c["papers"]] == ["2", "1"]
    assert any(e["id"] == "2026-11-26.json" and e["status"] == "failed" for e in c["entries"])


def test_render_sections(tmp_path):
    _seed(tmp_path)
    md = report.render(report.collect(tmp_path, "2026-W48"))
    assert md.startswith("# Haftalık laboratuvar raporu — 2026-W48")
    assert "Deney çalıştırması: **3** (başarılı 2, başarısız/zaman aşımı/red 1)" in md
    assert "| `prime_sieve` | 2 |" in md and "son çalıştırma" in md
    assert "hızlanma | test" not in md  # en son çalıştırma gösterilir
    assert "**timeout**" in md and "120 sn" in md
    assert md.index("Yüksek puan") < md.index("Düşük puan")
    assert "B — gerçek deneyle doğrulanmış" in md


def test_empty_week(tmp_path):
    md = report.render(report.collect(tmp_path, "2026-W10"))
    assert "başarılı deney yok" in md and "kayıtlı başarısızlık yok" in md


def test_write_weekly(tmp_path):
    _seed(tmp_path)
    out = report.write_weekly(tmp_path, "2026-W48")
    assert out == tmp_path / "reports" / "weekly" / "2026-W48.md"
    assert list(journal.read(tmp_path))[-1]["kind"] == "report"


def test_corrupt_journal_line(tmp_path):
    tmp_path.mkdir(exist_ok=True)
    (tmp_path / "journal.jsonl").write_text('{"ts": "2026-11-24T00:00:00+00:00"}\nbozuk\n',
                                            encoding="utf-8")
    entries = list(journal.read(tmp_path))
    assert entries[1]["status"] == "failed"
