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
    for d in ["config", "lab", ".github"]:
        shutil.copytree(ROOT / d, dst / d, ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy(ROOT / "requirements.txt", dst / "requirements.txt")
    return dst


def test_repository_is_clean():
    rep = sc.run_checks(ROOT)
    assert rep.violations == []


def test_clean_copy(repo):
    assert sc.run_checks(repo).violations == []


def _edit(path, old, new):
    text = path.read_text(encoding="utf-8")
    assert old in text, old
    path.write_text(text.replace(old, new), encoding="utf-8")


@pytest.mark.parametrize("old, new, expect", [
    ("timeout-minutes: 10", "timeout-minutes: 30", "timeout-minutes"),
    ("runs-on: ubuntu-latest", "runs-on: windows-latest", "runs-on"),
    ("concurrency:\n  group: ci-${{ github.ref }}\n  cancel-in-progress: true\n", "", "concurrency"),
    ("permissions:\n  contents: read\n", "", "permissions"),
    ("  pull_request:\n", "  pull_request_target:\n", "pull_request_target"),
    ("run: python -m pytest -q", "run: echo ${{ github.event.pull_request.title }}", "env üzerinden"),
])
def test_ci_workflow_violations(repo, old, new, expect):
    _edit(repo / ".github/workflows/ci.yml", old, new)
    v = sc.run_checks(repo).violations
    assert any(expect in x for x in v), v


def test_missing_timeout(repo):
    _edit(repo / ".github/workflows/ci.yml", "    timeout-minutes: 10\n", "")
    assert any("timeout-minutes None" in x for x in sc.run_checks(repo).violations)


def test_experiment_options_must_match_allowlist(repo):
    _edit(repo / ".github/workflows/experiment-runner.yml", "          - prime_sieve\n",
          "          - prime_sieve\n          - shell_exec\n")
    assert any("izin listesiyle" in x for x in sc.run_checks(repo).violations)


def test_secret_detection(repo):
    token = "ghp_" + "A" * 36
    (repo / "lab" / "leak.py").write_text(f'TOKEN = "{token}"\n', encoding="utf-8")
    assert any("GitHub token" in x for x in sc.run_checks(repo).violations)


def test_paid_api_import_and_host(repo):
    (repo / "lab" / "llm.py").write_text(
        "import anthropic\nURL = 'https://api.openai.com/v1'\n", encoding="utf-8")
    v = sc.run_checks(repo).violations
    assert any("SDK importu: anthropic" in x for x in v)
    assert any("ücretli LLM API adresi" in x for x in v)


def test_paid_dependency(repo):
    (repo / "requirements.txt").write_text("PyYAML\nopenai>=1\n", encoding="utf-8")
    assert any("bağımlılığı: openai" in x for x in sc.run_checks(repo).violations)


def test_budget_and_registry(repo):
    _edit(repo / "config/lab.yaml", "monthly_usd: 0", "monthly_usd: 20")
    _edit(repo / "lab/experiments.py", '    "prime_sieve": prime_sieve,\n', "")
    v = sc.run_checks(repo).violations
    assert any("monthly_usd" in x for x in v)
    assert any("kodda olmayan deney" in x for x in v)


def test_main_exit_codes(repo, capsys):
    assert sc.main(["--root", str(repo)]) == 0
    _edit(repo / "config/lab.yaml", "monthly_usd: 0", "monthly_usd: 1")
    assert sc.main(["--root", str(repo)]) == 1
    assert "İHLAL" in capsys.readouterr().out
