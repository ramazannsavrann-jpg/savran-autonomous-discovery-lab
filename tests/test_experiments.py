"""Deney motoru: izin listesi, süre/bellek sınırı, ağ ve alt süreç engeli, ortam temizliği,
tekrar önleme, başarısızlık kaydı, karşılaştırma. Deney süreçleri gerçekten başlatılır."""
import datetime as dt
import json

import pytest

from conftest import edit_config
from lab.config import load
from lab.experiments import runner

MODULES = {
    "t_sleep": "import time\ndef run(p):\n    time.sleep(60)\n    return {'metrics': {}, 'correct': True}\n",
    "t_memory": "def run(p):\n    b = bytearray(1024 * 1024 * 1024)\n    return {'metrics': {'n': len(b)}, 'correct': True}\n",
    "t_network": "import socket\ndef run(p):\n    socket.create_connection(('example.com', 80), timeout=2)\n    return {'metrics': {}, 'correct': True}\n",
    "t_subprocess": "import subprocess\ndef run(p):\n    subprocess.run(['echo', 'x'])\n    return {'metrics': {}, 'correct': True}\n",
    "t_env": "import os\ndef run(p):\n    return {'metrics': {'secret_visible': int('SAVRAN_TEST_SECRET' in os.environ),"
             " 'n_env': len(os.environ)}, 'correct': True}\n",
    "t_wrong": "def run(p):\n    return {'metrics': {'x': p.get('x', 1)}, 'correct': False, 'notes': 'bilerek yanlış'}\n",
    "t_ok": "def run(p):\n    return {'metrics': {'x': p.get('x', 1)}, 'correct': True}\n",
}


@pytest.fixture
def xlab(lab_root):
    mods = lab_root / "lab" / "experiments" / "modules"
    for name, src in MODULES.items():
        (mods / f"{name}.py").write_text(src, encoding="utf-8")

    def add(cfg):
        for name in MODULES:
            cfg["experiments"]["allowed"][name] = {"project": "mathematical-discovery", "timeout_seconds": 3,
                                                   "memory_mb": 128, "default_params": {"x": 1}}
    edit_config(lab_root, add)
    return load(lab_root)


def test_not_allowlisted_rejected(lab):
    with pytest.raises(runner.NotAllowed, match="izinli deney listesinde yok"):
        runner.run(lab, "os_system")


def test_allowlisted_but_missing_module_rejected(lab_root):
    edit_config(lab_root, lambda c: c["experiments"]["allowed"].update(
        {"ghost": {"project": "virtual-chip", "timeout_seconds": 5, "memory_mb": 64}}))
    with pytest.raises(runner.NotAllowed, match="modül dosyası yok"):
        runner.run(load(lab_root), "ghost")


def test_param_types_restricted(xlab):
    with pytest.raises(ValueError, match="yalnız sayı"):
        runner.run(xlab, "t_ok", {"x": [1, 2]})


def test_timeout(xlab):
    rec = runner.run(xlab, "t_sleep")
    assert rec["status"] == "timeout"
    assert (xlab.root / "research" / "failed-attempts" / f"{rec['id']}.md").exists()


def test_memory_limit(xlab):
    rec = runner.run(xlab, "t_memory")
    assert rec["status"] == "error" and "MemoryError" in rec["error"]


def test_network_blocked_inside_experiment(xlab):
    rec = runner.run(xlab, "t_network")
    assert rec["status"] == "error" and "ağ/alt süreç kapalı" in rec["error"]


def test_subprocess_blocked_inside_experiment(xlab):
    rec = runner.run(xlab, "t_subprocess")
    assert rec["status"] == "error" and "PermissionError" in rec["error"]


def test_environment_is_clean(xlab, monkeypatch):
    monkeypatch.setenv("SAVRAN_TEST_SECRET", "gizli")
    rec = runner.run(xlab, "t_env")
    assert rec["status"] == "ok" and rec["metrics"]["secret_visible"] == 0


def test_incorrect_result_recorded_as_failure(xlab):
    rec = runner.run(xlab, "t_wrong")
    assert rec["status"] == "incorrect"
    md = (xlab.root / "research" / "failed-attempts" / f"{rec['id']}.md").read_text()
    assert "bilerek yanlış" in md and "DOLDURULACAK" in md


def test_repeats_until_target_then_skipped_unless_forced(xlab, monkeypatch):
    monkeypatch.delenv("GITHUB_ACTIONS", raising=False)
    now = dt.datetime(2026, 11, 30, 12, 0, 0, tzinfo=dt.timezone.utc)
    runs = [runner.run(xlab, "t_ok", now=now) for _ in range(3)]  # repeat_target = 3
    # Aynı saniyedeki kayıtlar birbirinin üzerine yazmaz.
    assert [r["id"] for r in runs] == [runs[0]["id"], runs[0]["id"] + "-2", runs[0]["id"] + "-3"]
    again = runner.run(xlab, "t_ok", now=now)
    assert again["skipped"] and "3 kez" in again["reason"] and again["id"] == runs[-1]["id"]
    forced = runner.run(xlab, "t_ok", force=True, now=now)
    assert forced["id"] == runs[0]["id"] + "-4" and not forced.get("skipped")
    assert len(list((xlab.root / "research" / "experiments").glob("EXP-*t_ok*.json"))) == 4
    assert len(runner.history(xlab, "t_ok")) == 4


def test_repeat_target_is_per_environment(xlab, monkeypatch):
    monkeypatch.delenv("GITHUB_ACTIONS", raising=False)
    for _ in range(3):
        runner.run(xlab, "t_ok")
    assert runner.run(xlab, "t_ok")["skipped"]
    monkeypatch.setenv("GITHUB_ACTIONS", "true")  # başka ortam: yeniden ölçülür
    rec = runner.run(xlab, "t_ok")
    assert not rec.get("skipped") and rec["environment"]["runner"] == "github-actions"


def test_comparison_prefers_same_params(xlab):
    a = runner.run(xlab, "t_ok", {"x": 10})
    runner.run(xlab, "t_ok", {"x": 20})
    c = runner.run(xlab, "t_ok", {"x": 12}, force=True)
    assert c["comparison"]["previous_id"] != a["id"] or c["comparison"]["same_params"] is False
    d = runner.run(xlab, "t_ok", {"x": 10}, force=True)
    assert d["comparison"]["previous_id"] == a["id"] and d["comparison"]["same_params"]


def test_compare_delta():
    prev = {"id": "A", "params": {"n": 1}, "fingerprint": "f", "metrics": {"t": 2.0, "label": "SW"}}
    cur = {"params": {"n": 1}, "fingerprint": "f", "metrics": {"t": 1.0, "label": "SW"}}
    out = runner.compare(prev, cur)
    assert out["delta"] == {"t": {"previous": 2.0, "current": 1.0, "change_pct": -50.0}}


@pytest.mark.parametrize("name", ["sieve_compare", "sha256d_software", "collatz_records"])
def test_real_modules_correct_small_params(lab, name):
    small = {"sieve_compare": {"limit": 100_000, "repeats": 1}, "sha256d_software": {"hashes": 2000},
             "collatz_records": {"start": 1, "stop": 20_000}}[name]
    rec = runner.run(lab, name, small)
    assert rec["status"] == "ok", rec.get("error")
    saved = json.loads((lab.root / "research" / "experiments" / f"{rec['id']}.json").read_text())
    assert saved["correct"] is True and saved["environment"]["runner"] in {"local", "github-actions"}
