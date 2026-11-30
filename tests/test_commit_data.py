"""scripts/commit_data.sh — yerel bare repo ile uçtan uca (ağsız)."""
import shutil
import subprocess

import pytest

from conftest import ROOT

pytestmark = pytest.mark.skipif(not (shutil.which("git") and shutil.which("bash")), reason="git/bash yok")


def git(*a, cwd):
    return subprocess.run(["git", *a], cwd=cwd, check=True, capture_output=True, text=True).stdout


@pytest.fixture
def work(tmp_path):
    remote, w = tmp_path / "remote.git", tmp_path / "work"
    git("init", "-q", "--bare", "-b", "main", str(remote), cwd=tmp_path)
    git("init", "-q", "-b", "main", str(w), cwd=tmp_path)
    for d in ("scripts", "config", "lab", "projects", ".github"):
        shutil.copytree(ROOT / d, w / d, ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy(ROOT / ".gitignore", w / ".gitignore")
    (w / "research").mkdir()
    (w / "research" / ".gitkeep").write_text("")
    git("add", "-A", cwd=w)
    git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "init", cwd=w)
    git("remote", "add", "origin", str(remote), cwd=w)
    git("push", "-q", "origin", "main", cwd=w)
    return w, remote


def commit(w, msg="veri"):
    return subprocess.run(["bash", "scripts/commit_data.sh", msg], cwd=w, capture_output=True, text=True,
                          env={"PATH": "/usr/bin:/bin:/usr/local/bin", "HOME": str(w), "LAB_PUSH_BRANCH": "main",
                               "GIT_CONFIG_NOSYSTEM": "1"})


def test_data_only_change_is_committed_and_pushed(work):
    w, remote = work
    (w / "research" / "scan-log.jsonl").write_text("{}\n")
    (w / "reports" / "weekly").mkdir(parents=True)
    (w / "reports" / "weekly" / "2026-W48.md").write_text("# rapor\n")
    r = commit(w, "test verisi")
    assert r.returncode == 0, r.stderr + r.stdout
    files = git("show", "--name-only", "--format=", "main", cwd=remote).split()
    assert sorted(files) == ["reports/weekly/2026-W48.md", "research/scan-log.jsonl"]
    assert git("log", "-1", "--format=%s", "main", cwd=remote).strip() == "test verisi"


def test_change_outside_data_dirs_is_refused(work):
    w, remote = work
    before = git("rev-parse", "main", cwd=remote)
    (w / "research" / "a.json").write_text("{}")
    p = w / "config" / "lab.yaml"
    p.write_text(p.read_text().replace("paid_apis_allowed: false", "paid_apis_allowed: true"))
    r = commit(w)
    assert r.returncode == 1 and "REDDEDİLDİ" in r.stderr and "config/lab.yaml" in r.stderr
    assert git("rev-parse", "main", cwd=remote) == before


def test_new_file_outside_data_dirs_is_refused(work):
    w, _ = work
    (w / "kotu.py").write_text("x")
    r = commit(w)
    assert r.returncode == 1 and "kotu.py" in r.stderr


def test_no_changes(work):
    w, _ = work
    r = commit(w)
    assert r.returncode == 0 and "Değişiklik yok" in r.stdout
