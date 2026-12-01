import json

from conftest import ROOT

from lab import cli, dashboard


def test_build_on_empty_lab(lab):
    d = dashboard.build(lab)
    assert d["schema"] == dashboard.SCHEMA and d["totals"]["experiments"] == 0
    assert d["weekly"] is None and d["hypotheses"] == [] and d["gaps"]["backtest"] is None
    json.dumps(d)  # JSON'a çevrilebilir


def test_build_reads_research_records(lab_root, lab):
    R = lab_root / "research"
    (R / "actions-log.jsonl").write_text(json.dumps({"ts": "2026-12-01T10:00:00+00:00", "workflow": "ci", "status": "success",
                                                      "seconds": 12, "billed_minutes": 1, "url": "https://x"}) + "\n")
    (R / "scan-log.jsonl").write_text(json.dumps({"date": "2026-12-01", "requests": 3, "fetched": 9, "new": 2,
                                                   "duplicates": 7, "errors": [{"source": "arxiv", "error": "429"}]}) + "\n")
    (R / "conjectures").mkdir()
    (R / "conjectures" / "EXP-1.json").write_text(json.dumps({
        "experiment_id": "EXP-1", "profile": "p", "status": "ok", "metrics": {"pcfs_scanned": 10},
        "literature_check": {"known_in_dictionary": 1},
        "conjectures": [{"formula": "f1", "value": "v1", "digits_matched": 60, "novelty": "bilinmiyor",
                         "literature": {"status": "sözlükte yok (yenilik kanıtı değil)"}},
                        {"formula": "f2", "value": "v2", "digits_matched": 70, "novelty": "x",
                         "literature": {"status": "bilinen (sözlükte kuyruk eşleşmesi)"}}]}))
    (lab_root / "HANDOFF.md").write_text("# H\n\n## Sıradaki işler (sırayla)\n**A.** birinci iş\ndevamı\n**B.** ikinci\n\n## Son\n")
    d = dashboard.build(lab)
    assert d["workflows"][0]["workflow"] == "ci" and d["totals"]["actions_minutes_this_month"] in (0, 1)
    assert d["scans"][0]["errors"] == 1 and d["last_scan_errors"][0]["source"] == "arxiv"
    assert [c["formula"] for c in d["formulas"]["candidates"]] == ["f1"]
    assert d["focus"] == ["**A.** birinci iş devamı", "**B.** ikinci"]


def test_cli_dashboard_writes_file(lab_root, tmp_path):
    out = tmp_path / "x" / "dashboard.json"
    assert cli.main(["--root", str(lab_root), "dashboard", "--out", str(out)]) == 0
    assert json.loads(out.read_text())["schema"] == dashboard.SCHEMA


def test_site_files_present_and_manifest_valid():
    site = ROOT / "site"
    for f in ("index.html", "app.js", "style.css", "sw.js", "manifest.webmanifest"):
        assert (site / f).is_file(), f
    m = json.loads((site / "manifest.webmanifest").read_text())
    assert m["display"] == "standalone" and m["start_url"] == "./"
    for icon in m["icons"]:
        assert (site / icon["src"]).is_file()
    assert {i["sizes"] for i in m["icons"]} >= {"192x192", "512x512"}
    html = (site / "index.html").read_text()
    assert 'rel="manifest"' in html and "app.js" in html
    js = (site / "app.js").read_text()
    assert "innerHTML" in js and "esc(" in js  # veri HTML'e kaçışla girer
    assert "token" not in js.lower()           # tarayıcı kodunda anahtar yok
