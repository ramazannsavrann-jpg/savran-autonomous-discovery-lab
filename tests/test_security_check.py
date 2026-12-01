import importlib.util
import shutil

import pytest

from conftest import ROOT

spec = importlib.util.spec_from_file_location("security_check", ROOT / "scripts" / "security_check.py")
sc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sc)


@pytest.fixture
def repo(tmp_path):
    dst = tmp_path / "repo"
    for d in ("config", "lab", "projects", ".github"):
        shutil.copytree(ROOT / d, dst / d, ignore=shutil.ignore_patterns("__pycache__"))
    for f in ("requirements.txt", ".gitignore"):
        shutil.copy(ROOT / f, dst / f)
    return dst


def edit(path, old, new):
    t = path.read_text(encoding="utf-8")
    assert old in t, old
    path.write_text(t.replace(old, new, 1), encoding="utf-8")


def violations(repo):
    return sc.run_checks(repo).violations


def test_repository_is_clean():
    assert sc.run_checks(ROOT).violations == []


def test_clean_copy(repo):
    assert violations(repo) == []


CI = ".github/workflows/ci.yml"
DR = ".github/workflows/daily-research.yml"


@pytest.mark.parametrize("f, old, new, expect", [
    (CI, "timeout-minutes: 10", "timeout-minutes: 30", "timeout-minutes"),
    (CI, "    timeout-minutes: 10\n", "", "timeout-minutes None"),
    (CI, "runs-on: ubuntu-latest", "runs-on: macos-latest", "runs-on"),
    (CI, "runs-on: ubuntu-latest", "runs-on: ubuntu-latest-16-cores", "runs-on"),
    (CI, "concurrency:\n  group: ci-${{ github.ref }}\n  cancel-in-progress: true\n", "", "concurrency"),
    (CI, "permissions:\n  contents: read\n", "", "permissions eksik"),
    (CI, "permissions:\n  contents: read\n", "permissions: write-all\n", "geniş yetki"),
    (CI, "permissions:\n  contents: read\n", "permissions:\n  contents: read\n  actions: write\n", "geniş yetki"),
    (CI, "  push:\n", "  pull_request_target:\n", "pull_request_target"),
    (CI, "    timeout-minutes: 10\n", "    timeout-minutes: 10\n    strategy:\n      matrix:\n        v: [1, 2]\n", "matrix"),
    (CI, "run: python -m pytest -q", "run: echo ${{ github.event.head_commit.message }}", "env ile"),
    (DR, "scripts/commit_data.sh \"research", "git push origin main; scripts/commit_data.sh \"research", "commit_data.sh ile"),
])
def test_workflow_violations(repo, f, old, new, expect):
    edit(repo / f, old, new)
    v = violations(repo)
    assert any(expect in x for x in v), v


def test_experiment_options_must_match_allowlist(repo):
    edit(repo / ".github/workflows/experiment-runner.yml", "          - collatz_records\n",
         "          - collatz_records\n          - shell\n")
    assert any("izinli liste" in x for x in violations(repo))


@pytest.mark.parametrize("old, new, expect", [
    ("paid_apis_allowed: false", "paid_apis_allowed: true", "paid_apis_allowed"),
    ("timeout_seconds: 60", "timeout_seconds: 590", "timeout_seconds"),
])
def test_config_violations(repo, old, new, expect):
    edit(repo / "config/lab.yaml", old, new)
    assert any(expect in x for x in violations(repo))


def test_scheduled_total_budget(repo):
    p = repo / "config/lab.yaml"
    p.write_text(p.read_text().replace("timeout_seconds: 60", "timeout_seconds: 300"))
    assert any("en kötü süresi" in x for x in violations(repo))


def test_missing_module(repo):
    (repo / "lab/experiments/modules/collatz_records.py").unlink()
    assert any("modül dosyası yok" in x for x in violations(repo))


@pytest.mark.parametrize("src", ["import socket\n", "from urllib.request import urlopen\n",
                                 "import subprocess as sp\n", "import ctypes\n", "x = __import__('socket')\n"])
def test_forbidden_imports_in_experiments(repo, src):
    (repo / "lab/experiments/modules/kotu.py").write_text(src + "def run(p):\n    return {}\n")
    assert any("yasak import" in x for x in violations(repo))


def test_secret_detection(repo):
    (repo / "lab/leak.py").write_text('T = "ghp_' + "A" * 36 + '"\nK = "sk-ant-' + "b" * 30 + '"\n')
    v = violations(repo)
    assert any("GitHub token" in x for x in v) and any("Anthropic" in x for x in v)


def test_paid_api_usage(repo):
    (repo / "lab/llm.py").write_text("import anthropic\nfrom openai import OpenAI\nU='https://api.openai.com/v1'\n")
    v = violations(repo)
    assert sum("SDK importu" in x for x in v) == 2 and any("API adresi" in x for x in v)


def test_paid_dependency(repo):
    (repo / "requirements.txt").write_text("PyYAML\nanthropic>=0.40\n")
    assert any("bağımlılığı: anthropic" in x for x in violations(repo))


def test_gitignore_env(repo):
    (repo / ".gitignore").write_text("__pycache__/\n")
    assert any(".env" in x for x in violations(repo))


def test_bot_diff_rules():
    assert sc.bot_diff_violations(["research/a.json", "reports/weekly/x.md", ""]) == []
    assert sc.bot_diff_violations(["research/a.json", "config/lab.yaml", "scripts/security_check.py"]) == \
        ["config/lab.yaml", "scripts/security_check.py"]
    assert sc.bot_diff_violations(["researchX/a"]) == ["researchX/a"]


def test_main_exit_codes(repo, capsys):
    assert sc.main(["--root", str(repo)]) == 0
    edit(repo / "config/lab.yaml", "paid_apis_allowed: false", "paid_apis_allowed: true")
    assert sc.main(["--root", str(repo)]) == 1
    assert "İHLAL" in capsys.readouterr().out


PG = ".github/workflows/pages.yml"


@pytest.mark.parametrize("f, old, new, expect", [
    (PG, "  contents: read\n  pages: write", "  contents: write\n  pages: write", "geniş yetki"),
    (PG, "  id-token: write\n", "  id-token: write\n  actions: write\n", "geniş yetki"),
    (PG, "      - uses: actions/configure-pages@v5", "      - uses: someone/deploy@v1\n      - uses: actions/configure-pages@v5", "izinsiz action"),
    (PG, "timeout-minutes: 5", "timeout-minutes: 20", "timeout-minutes"),
])
def test_pages_exception_is_narrow(repo, f, old, new, expect):
    edit(repo / f, old, new)
    v = violations(repo)
    assert any(expect in x for x in v), v


def test_pages_permissions_not_allowed_elsewhere(repo):
    edit(repo / CI, "permissions:\n  contents: read\n", "permissions:\n  contents: read\n  pages: write\n  id-token: write\n")
    v = violations(repo)
    assert any("geniş yetki" in x for x in v), v
