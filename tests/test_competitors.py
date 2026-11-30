import datetime as dt
import json

import pytest

from conftest import edit_config  # noqa: F401
from lab import cli, competitors, report
from lab.config import ConfigError, load
from lab.http import BudgetExceeded


class CompClient:
    def __init__(self, stars=100, max_requests=1000):
        self.count, self.stars, self.max_requests, self.calls = 0, stars, max_requests, []

    def get_json(self, url, params=None, headers=None):
        if self.count >= self.max_requests:
            raise BudgetExceeded("istek sınırı doldu")
        self.count += 1
        self.calls.append(url)
        if url.endswith("/releases/latest"):
            if "cgminer" in url:
                raise OSError("HTTP 404")
            return {"tag_name": "v1.0", "published_at": "2026-11-01T00:00:00Z"}
        if url.startswith(competitors.GH):
            return {"stargazers_count": self.stars, "forks_count": 7, "open_issues_count": 3,
                    "pushed_at": "2026-11-29T10:00:00Z", "license": {"spdx_id": "MIT"},
                    "archived": "cgminer" in url}
        if url.startswith(competitors.HF):
            return {"downloads": 5000 + self.stars, "likes": 9, "lastModified": "2026-11-20T00:00:00Z"}
        raise AssertionError(url)


def test_entries_from_projects(lab):
    names = {e["name"] for e in competitors.entries(lab)}
    assert {"Yosys", "LangChain", "mathlib4", "llama.cpp", "Qwen2.5-Coder"} <= names


def test_snapshot_and_compare(lab):
    competitors.snapshot(lab, CompClient(stars=100), today=dt.date(2026, 11, 23))
    snap = competitors.snapshot(lab, CompClient(stars=130), today=dt.date(2026, 11, 30))
    assert snap["errors"] == []
    cg = next(i for i in snap["items"] if i["name"] == "cgminer")
    assert cg["archived"] is True and cg["latest_release"] is None  # sürümsüz depo 404 → None
    rows = competitors.compare(lab, dt.date(2026, 11, 30),
                               {"virtual-chip": [{"title": "Yosys based flow", "summary": ""},
                                                 {"title": "pyosys", "summary": "yosysx"}]})
    y = next(r for r in rows if r["name"] == "Yosys")
    assert y["stars_delta"] == 30 and y["previous_snapshot"] == "2026-11-23"
    assert y["mentions"] == 1  # kelime sınırı: "pyosys"/"yosysx" sayılmaz
    q = next(r for r in rows if r["name"] == "Qwen2.5-Coder")
    assert q["hf_downloads_delta"] == 30 and "stars" not in q


def test_budget_stops_snapshot(lab):
    snap = competitors.snapshot(lab, CompClient(max_requests=3), today=dt.date(2026, 11, 30))
    assert any("istek sınırı" in e["error"] for e in snap["errors"])
    assert (lab.root / "research" / "competitors" / "2026-11-30.json").exists()


def test_compare_without_snapshots(lab):
    assert competitors.compare(lab, dt.date(2026, 11, 30)) == []


@pytest.mark.parametrize("bad", [
    "competitors: {a: 1}\n",
    "competitors:\n  - name: X\n",
    "competitors:\n  - name: X\n    github: 'bad name; rm'\n",
])
def test_invalid_competitors(lab_root, bad):
    p = lab_root / "projects" / "virtual-chip.yaml"
    t = p.read_text(encoding="utf-8")
    p.write_text(t[:t.index("competitors:")] + bad, encoding="utf-8")
    with pytest.raises(ConfigError):
        load(lab_root)


def test_report_section(lab):
    competitors.snapshot(lab, CompClient(stars=100), today=dt.date(2026, 11, 23))
    competitors.snapshot(lab, CompClient(stars=110), today=dt.date(2026, 11, 29))
    md = report.render(lab, report.collect(lab, "2026-W48"))
    assert "## Rakip ve alternatif teknolojiler" in md
    assert "| virtual-chip | Yosys | 110 (+10) |" in md and "arşivlenmiş" in md


def test_cli_competitors(lab_root, capsys, monkeypatch):
    orig = competitors.snapshot
    monkeypatch.setattr(competitors, "snapshot", lambda lab, **kw: orig(lab, CompClient(), **kw))
    assert cli.main(["--root", str(lab_root), "competitors"]) == 0
    out = capsys.readouterr().out
    assert "rakip ölçüldü" in out and "ARŞİVLENMİŞ" in out
    saved = json.loads(next((lab_root / "research" / "competitors").glob("*.json")).read_text())
    assert len(saved["items"]) == len(competitors.entries(load(lab_root)))
