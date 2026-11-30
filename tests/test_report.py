import datetime as dt
import json

import pytest

from lab import hypothesis, report


def test_week_helpers():
    assert report.week_range("2026-W48") == (dt.date(2026, 11, 23), dt.date(2026, 11, 29))
    assert report.week_of(dt.date(2026, 11, 30)) == "2026-W49"
    assert report.week_of(dt.date(2027, 1, 1)) == "2026-W53"
    for bad in ("2026-48", "W48", "2026-W99", "", None):
        with pytest.raises(ValueError):
            report.week_range(bad)


def _seed(lab):
    R = lab.root / "research"
    for day, pid, recs in [
        ("2026-11-24", "virtual-chip", [{"title": "Düşük puanlı", "url": "u1", "source": "arxiv",
                                         "reliability": "preprint", "published": "2026-11-20",
                                         "projects": {"virtual-chip": 1}}]),
        ("2026-11-26", "virtual-chip", [{"title": f"Yüksek {i}", "url": f"h{i}", "source": "crossref",
                                         "reliability": "indexed-publication", "published": None,
                                         "projects": {"virtual-chip": 10 + i}} for i in range(12)]),
        ("2026-11-30", "virtual-chip", [{"title": "Hafta dışı", "url": "x", "source": "arxiv",
                                         "reliability": "preprint", "projects": {"virtual-chip": 99}}]),
    ]:
        (R / "inbox" / day).mkdir(parents=True)
        (R / "inbox" / day / f"{pid}.json").write_text(json.dumps(recs), encoding="utf-8")
    (R / "experiments").mkdir()
    for i, (started, status, comp) in enumerate([
        ("2026-11-24T03:00:00+00:00", "ok", None),
        ("2026-11-25T03:00:00+00:00", "ok", {"previous_id": "EXP-a", "same_params": True, "same_fingerprint": True,
                                             "delta": {"t": {"previous": 2, "current": 1, "change_pct": -50.0}}}),
        ("2026-11-26T03:00:00+00:00", "timeout", None),
        ("2026-12-01T03:00:00+00:00", "ok", None)]):
        (R / "experiments" / f"EXP-{i}.json").write_text(json.dumps({
            "id": f"EXP-{i}", "project": "mathematical-discovery", "started": started, "status": status,
            "metrics": {"t": 1}, "comparison": comp, "environment": {"runner": "github-actions", "cpus": 4},
            "wall_seconds": 1.5}), encoding="utf-8")
    (R / "failed-attempts").mkdir()
    (R / "failed-attempts" / "EXP-20261126-030000-t.md").write_text("## Analiz\n\nDOLDURULACAK\n")
    (R / "failed-attempts" / "EXP-20261101-030000-t.md").write_text("eski")
    (R / "scan-log.jsonl").write_text("\n".join(json.dumps(x) for x in [
        {"date": "2026-11-24", "requests": 29, "duplicates": 5, "errors": []},
        {"date": "2026-11-25", "requests": 3, "duplicates": 0,
         "errors": [{"source": "crossref", "query": "q|x", "error": "TimeoutError: yavaş"}]},
        {"date": "2026-11-10", "requests": 99, "errors": []}]) + "\nbozuk satır\n", encoding="utf-8")
    report.log_run(lab, "daily-research", "success", 75, now=dt.datetime(2026, 11, 24, 4, tzinfo=dt.timezone.utc))
    report.log_run(lab, "experiment-runner", "failure", 30, "https://run/1",
                   now=dt.datetime(2026, 11, 25, 4, tzinfo=dt.timezone.utc))
    hypothesis.new(lab, "virtual-chip", "Midstate fikri")


def test_collect_filters_week(lab):
    _seed(lab)
    c = report.collect(lab, "2026-W48")
    assert len(c["records"]["virtual-chip"]) == 13
    assert c["records"]["virtual-chip"][0]["title"] == "Yüksek 11"
    assert [e["id"] for e in c["experiments"]] == ["EXP-0", "EXP-1", "EXP-2"]
    assert len(c["failed"]) == 1 and c["failed"][0]["analysed"] is False
    assert sum(s.get("requests", 0) for s in c["scans"]) == 32
    assert [r["billed_minutes"] for r in c["runs"]] == [2, 1]


def test_render_contents(lab):
    _seed(lab)
    md = report.render(lab, report.collect(lab, "2026-W48"))
    assert md.startswith("# Haftalık laboratuvar raporu — 2026-W48")
    assert "Yüksek 11" in md and "Yüksek 1](" not in md.split("Yüksek 11")[0]
    assert "Hafta dışı" not in md and "Düşük puanlı" not in md  # en iyi 10 dışında kalır
    assert "t -50.0%" in md and "ilk ölçüm" in md and "**timeout**" in md
    assert "**BEKLİYOR**" in md
    assert "H-virtual-chip-001" in md
    assert "TimeoutError: yavaş" in md and "q\\|x" in md
    assert "Dış istek: 32" in md and "faturalanabilir dakika: **3**" in md
    # 2 farklı günde 3 dk → günde 1,5 dk → 30 günde 45 dk; az veri uyarısı
    assert "aylık tahmin ≈ 45 dk (2 günlük kayıttan — 7 günden az veri" in md
    assert "Başarısız workflow" in md and "https://run/1" in md


def test_empty_week(lab):
    md = report.render(lab, report.collect(lab, "2026-W10"))
    assert "aylık tahmin: veri yok" in md
    assert "Bu hafta deney çalışmadı" in md and "Henüz hipotez yok" in md and "Hata yok" in md


def test_write(lab):
    out = report.write(lab, "2026-W48")
    assert out == lab.root / "reports" / "weekly" / "2026-W48.md" and out.exists()
