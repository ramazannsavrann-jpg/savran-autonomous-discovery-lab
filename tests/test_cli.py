import datetime as dt
import json

import pytest

from conftest import FakeClient
from lab import cli, research


def run(capsys, root, *args):
    rc = cli.main(["--root", str(root), *args])
    o = capsys.readouterr()
    return rc, o.out, o.err


def test_projects_and_experiments(capsys, lab_root):
    rc, out, _ = run(capsys, lab_root, "projects")
    assert rc == 0 and "virtual-chip" in out and "ücretli API: False" in out
    rc, out, _ = run(capsys, lab_root, "experiments")
    assert rc == 0 and "sieve_compare" in out and "programlı" in out and "henüz çalışmadı" in out


def test_bad_config_exit_2(capsys, lab_root):
    p = lab_root / "config" / "lab.yaml"
    p.write_text(p.read_text().replace("paid_apis_allowed: false", "paid_apis_allowed: true"))
    rc, _, err = run(capsys, lab_root, "projects")
    assert rc == 2 and "paid_apis_allowed" in err


def test_experiment_run_rejected_and_ok(capsys, lab_root):
    rc, _, err = run(capsys, lab_root, "experiment", "run", "rm_rf")
    assert rc == 2 and "REDDEDİLDİ" in err
    rc, out, _ = run(capsys, lab_root, "experiment", "run", "sieve_compare", "--param", "limit=10000",
                     "--param", "repeats=1")
    assert rc == 0 and "[ok]" in out and "78498" not in out and "1229" in out
    for _ in range(2):  # repeat_target = 3 başarılı ölçüm
        rc, out, _ = run(capsys, lab_root, "experiment", "run", "sieve_compare", "--param", "limit=10000",
                         "--param", "repeats=1")
        assert rc == 0 and "[ok]" in out
    rc, out, _ = run(capsys, lab_root, "experiment", "run", "sieve_compare", "--param", "limit=10000",
                     "--param", "repeats=1")
    assert rc == 0 and "[atlandı]" in out


def test_experiment_run_arg_errors(capsys, lab_root):
    assert run(capsys, lab_root, "experiment", "run")[0] == 2
    assert run(capsys, lab_root, "experiment", "run", "--scheduled", "sieve_compare")[0] == 2
    # Metin parametre kabul edilir ama deney içinde int() hatası → deney başarısız (1), kayıt tutulur.
    rc, _, err = run(capsys, lab_root, "experiment", "run", "sieve_compare", "--param", "limit=abc")
    assert rc == 1 and "ValueError" in err
    with pytest.raises(SystemExit):
        cli.main(["--root", str(lab_root), "experiment", "run", "x", "--param", "noequals"])


def test_parse_param_types():
    assert cli._parse_param("a=1") == ("a", 1)
    assert cli._parse_param("a=1.5") == ("a", 1.5)
    assert cli._parse_param("a=true") == ("a", True)
    assert cli._parse_param("a=metin") == ("a", "metin")


def test_scan_and_skip_if_done(capsys, lab_root, monkeypatch):
    orig = research.scan
    monkeypatch.setattr(research, "scan", lambda lab, **kw: orig(lab, client=FakeClient(), **kw))
    rc, out, _ = run(capsys, lab_root, "scan", "--project", "virtual-chip")
    assert rc == 0 and "17 istek" in out and "9 yeni" in out
    # Tek projelik tarama tam tarama sayılmaz → günlük tarama atlanmaz.
    rc, out, _ = run(capsys, lab_root, "scan", "--skip-if-done")
    assert rc == 0 and "atlandı" not in out and "60 istek" in out
    rc, out, _ = run(capsys, lab_root, "scan", "--skip-if-done")
    assert rc == 0 and "atlandı" in out


def test_scan_all_failed_returns_1(capsys, lab_root, monkeypatch):
    orig = research.scan
    monkeypatch.setattr(research, "scan", lambda lab, **kw: orig(
        lab, client=FakeClient(fail={"https://"}), **kw))
    rc, _, err = run(capsys, lab_root, "scan", "--project", "virtual-chip")
    assert rc == 1 and "HATA" in err


def test_hypothesis_commands(capsys, lab_root):
    rc, out, _ = run(capsys, lab_root, "hypothesis", "new", "virtual-chip", "Yeni fikir", "--source", "https://x")
    assert rc == 0 and "H-virtual-chip-001" in out
    rc, out, _ = run(capsys, lab_root, "hypothesis", "validate")
    assert rc == 0 and "1 hipotez" in out
    f = next((lab_root / "research" / "hypotheses").rglob("*.yaml"))
    f.write_text(f.read_text().replace("status: draft", "status: proposed"))
    rc, _, err = run(capsys, lab_root, "hypothesis", "validate")
    assert rc == 1 and "doldurulmamış" in err
    assert run(capsys, lab_root, "hypothesis", "new", "yok", "x")[0] == 2
    assert run(capsys, lab_root, "hypothesis", "inputs", "yok")[0] == 2
    rc, out, _ = run(capsys, lab_root, "hypothesis", "inputs", "virtual-chip")
    assert rc == 0 and "kayıt yok" in out


def test_report_and_log_run(capsys, lab_root):
    rc, out, _ = run(capsys, lab_root, "report", "--week", "2026-W48")
    assert rc == 0 and "reports/weekly/2026-W48.md" in out
    assert run(capsys, lab_root, "report", "--week", "hafta")[0] == 2
    rc, out, _ = run(capsys, lab_root, "report", "--previous")
    prev = (dt.date.today() - dt.timedelta(days=7)).isocalendar()
    assert rc == 0 and f"{prev[0]}-W{prev[1]:02d}" in out
    rc, out, _ = run(capsys, lab_root, "log-run", "--workflow", "ci", "--status", "success", "--seconds", "125")
    assert rc == 0 and "3 dk" in out
    line = (lab_root / "research" / "actions-log.jsonl").read_text().splitlines()[-1]
    assert json.loads(line)["billed_minutes"] == 3
