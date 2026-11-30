"""scripts/data_branch.sh — yerel bare repo ile (ağsız) uçtan uca test."""

import shutil
import subprocess

import pytest

from conftest import ROOT

SCRIPT = ROOT / "scripts" / "data_branch.sh"
pytestmark = pytest.mark.skipif(shutil.which("git") is None or shutil.which("bash") is None,
                                reason="git/bash yok")


def git(*args, cwd):
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout


def sh(*args, cwd):
    return subprocess.run(["bash", str(SCRIPT), *args], cwd=cwd, capture_output=True, text=True)


def test_prepare_publish_cycle(tmp_path):
    remote = tmp_path / "remote.git"
    work = tmp_path / "work"
    git("init", "-q", "--bare", str(remote), cwd=tmp_path)
    git("init", "-q", "-b", "main", str(work), cwd=tmp_path)
    git("remote", "add", "origin", str(remote), cwd=work)
    (work / "kod.py").write_text("x = 1\n")
    git("add", "kod.py", cwd=work)
    git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "init", cwd=work)
    git("push", "-q", "origin", "main", cwd=work)

    r = sh("prepare", cwd=work)
    assert r.returncode == 0, r.stderr
    assert sorted(p.name for p in (work / "lab-data").iterdir()) == [".git"]  # main dosyası sızmaz
    (work / "lab-data" / "journal.jsonl").write_text("{}\n")
    r = sh("publish", "ilk", cwd=work)
    assert r.returncode == 0, r.stderr

    r = sh("publish", "bos", cwd=work)
    assert r.returncode == 0 and "Değişiklik yok" in r.stdout

    files = git("ls-tree", "-r", "--name-only", "lab-data", cwd=remote).split()
    assert files == ["journal.jsonl"]
    assert git("ls-tree", "-r", "--name-only", "main", cwd=remote).split() == ["kod.py"]

    # Var olan dal yeniden hazırlanır ve içerik korunur.
    git("worktree", "remove", "--force", "lab-data", cwd=work)
    git("branch", "-D", "lab-data", cwd=work)
    r = sh("prepare", cwd=work)
    assert r.returncode == 0, r.stderr
    assert (work / "lab-data" / "journal.jsonl").read_text() == "{}\n"


def test_usage_error(tmp_path):
    assert sh("bilinmeyen", cwd=tmp_path).returncode == 2
