#!/usr/bin/env python3
"""SAVRAN laboratuvarı güvenlik ve kural denetimi. Ağ kullanmaz; bağımlılık: PyYAML.

Varsayılan mod (CI'da çalışır) — repo genelinde:
  1. Gizli anahtar desenleri (GitHub, AWS, Anthropic, OpenAI, Google, Slack, özel anahtar blokları)
  2. Ücretli API: anthropic/openai vb. SDK importu, API adresi veya bağımlılığı (sıfır bütçe)
  3. config/lab.yaml: paid_apis_allowed false; deney süreleri 10 dk'lık işe sığar; modüller var
  4. Deney modülleri: socket/subprocess/urllib/http/ctypes… importu yok (kum havuzuna ek savunma)
  5. Workflow'lar: üst düzey `permissions` + `concurrency`; her job `runs-on: ubuntu-latest`,
     `timeout-minutes` ≤ 10, matrix yok; `pull_request_target` yok; `run:` içinde doğrudan
     `${{ inputs.* }}` / `${{ github.event.* }}` yok; git commit/push yalnız scripts/commit_data.sh ile;
     experiment-runner seçenekleri izinli deney listesiyle aynı.
  6. .gitignore `.env` içeriyor.

--bot-diff modu (scripts/commit_data.sh çağırır): git'e eklenmiş (staged) değişiklikler yalnız
`research/` ve `reports/` altında olabilir; aksi halde commit reddedilir.

Çıkış: 0 temiz · 1 ihlal.
"""
from __future__ import annotations

import argparse
import ast
import re
import subprocess
import sys
from pathlib import Path

import yaml

MAX_JOB_MINUTES = 10
MAX_EXPERIMENT_BUDGET_SECONDS = 480   # 10 dk'lık işte kurulum + commit için pay bırakır
RUNNER = "ubuntu-latest"
PAGES_PERMS = {"contents": "read", "pages": "write", "id-token": "write"}
PAGES_ACTIONS = {"actions/checkout", "actions/setup-python", "actions/configure-pages",
                 "actions/upload-pages-artifact", "actions/deploy-pages"}
BOT_PATHS = ("research/", "reports/")

SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", ".venv", "node_modules", "target"}
TEXT_SUFFIXES = {".py", ".yml", ".yaml", ".md", ".txt", ".toml", ".json", ".jsonl", ".sh", ".cfg",
                 ".ini", ".lean", ".rs", ""}

SECRET_PATTERNS = {
    "GitHub token": re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{36}\b|\bgithub_pat_[A-Za-z0-9_]{40,}"),
    "AWS erişim anahtarı": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    "Anthropic API anahtarı": re.compile(r"\bsk-ant-[A-Za-z0-9_\-]{20,}"),
    "OpenAI API anahtarı": re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9]{32,}"),
    "Google API anahtarı": re.compile(r"\bAIza[0-9A-Za-z_\-]{35}\b"),
    "Slack token": re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}"),
    "Özel anahtar bloğu": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA |PGP )?PRIVATE KEY-----"),
}
PAID_SDKS = {"anthropic", "openai", "cohere", "mistralai", "replicate", "google.generativeai", "groq"}
PAID_PACKAGES = {"anthropic", "openai", "cohere", "mistralai", "replicate", "google-generativeai", "groq"}
PAID_HOSTS = re.compile(r"api\.anthropic\.com|api\.openai\.com|generativelanguage\.googleapis\.com"
                        r"|api\.cohere\.(?:ai|com)|api\.mistral\.ai|api\.replicate\.com|api\.groq\.com")
EXPERIMENT_FORBIDDEN_IMPORTS = {"socket", "subprocess", "urllib", "http", "requests", "ctypes", "ftplib",
                                "smtplib", "telnetlib", "pty", "asyncio", "multiprocessing", "ssl"}
INJECTION = re.compile(r"\$\{\{\s*(?:inputs\.|github\.event\.|github\.head_ref)")
RAW_GIT_WRITE = re.compile(r"\bgit\s+(?:-c\s+\S+\s+)*(?:commit|push)\b")


class Report:
    def __init__(self) -> None:
        self.violations: list[str] = []
        self.checked: list[str] = []

    def fail(self, where: str, msg: str) -> None:
        self.violations.append(f"{where}: {msg}")


def iter_files(root: Path):
    for p in sorted(root.rglob("*")):
        rel = p.relative_to(root)
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        if p.is_file() and p.suffix in TEXT_SUFFIXES and p.stat().st_size < 5_000_000:
            yield p, rel


def check_secrets(root: Path, rep: Report) -> None:
    me = Path(__file__).resolve()
    for p, rel in iter_files(root):
        if p.resolve() == me:
            continue
        try:
            text = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for name, pat in SECRET_PATTERNS.items():
            for m in pat.finditer(text):
                rep.fail(f"{rel}:{text.count(chr(10), 0, m.start()) + 1}", f"olası gizli anahtar: {name}")
    rep.checked.append("gizli anahtar taraması")


def check_paid_apis(root: Path, rep: Report) -> None:
    me = Path(__file__).resolve()
    for p, rel in iter_files(root):
        # Belgeler, testler ve araştırma kayıtları yasağı anlatabilir / makale başlığı içerebilir.
        if p.resolve() == me or rel.parts[0] in {"docs", "tests", "research", "reports"} or p.suffix == ".md":
            continue
        text = p.read_text(encoding="utf-8", errors="ignore")
        if PAID_HOSTS.search(text):
            rep.fail(str(rel), "ücretli LLM API adresi (sıfır bütçe kuralı)")
        if p.suffix == ".py":
            try:
                tree = ast.parse(text)
            except SyntaxError as e:
                rep.fail(str(rel), f"Python sözdizimi hatası: {e}")
                continue
            for mod, line in _imports(tree):
                if mod in PAID_SDKS or mod.split(".")[0] in {"anthropic", "openai"}:
                    rep.fail(f"{rel}:{line}", f"ücretli API SDK importu: {mod}")
        if re.match(r"requirements.*\.txt$", p.name) or p.name == "pyproject.toml":
            for ln in text.splitlines():
                pkg = re.split(r"[<>=!~\[ ;\"',]", ln.strip().strip("\"'"), maxsplit=1)[0].lower()
                if pkg in PAID_PACKAGES:
                    rep.fail(str(rel), f"ücretli API bağımlılığı: {pkg}")
    rep.checked.append("ücretli API taraması")


def _imports(tree: ast.AST):
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                yield a.name, node.lineno
        elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
            yield node.module, node.lineno
        elif (isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "__import__"
              and node.args and isinstance(node.args[0], ast.Constant)):
            yield str(node.args[0].value), node.lineno


def check_config(root: Path, rep: Report) -> dict:
    p = root / "config" / "lab.yaml"
    if not p.is_file():
        rep.fail("config/lab.yaml", "bulunamadı")
        return {}
    try:
        cfg = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError as e:
        rep.fail("config/lab.yaml", f"YAML hatası: {e}")
        return {}
    if (cfg.get("budget") or {}).get("paid_apis_allowed") is not False:
        rep.fail("config/lab.yaml", "budget.paid_apis_allowed false olmalı")
    exps = (cfg.get("experiments") or {})
    allowed = exps.get("allowed") or {}
    mods = root / "lab" / "experiments" / "modules"
    for name, spec in allowed.items():
        t = (spec or {}).get("timeout_seconds")
        if not isinstance(t, int) or not 0 < t <= MAX_EXPERIMENT_BUDGET_SECONDS:
            rep.fail("config/lab.yaml", f"{name}: timeout_seconds 1..{MAX_EXPERIMENT_BUDGET_SECONDS} olmalı "
                                        f"({MAX_JOB_MINUTES} dk'lık işe sığmalı)")
        if not (mods / f"{name}.py").is_file():
            rep.fail("config/lab.yaml", f"{name}: modül dosyası yok (lab/experiments/modules/{name}.py)")
    sched = exps.get("scheduled") or []
    repeat = exps.get("repeat_target", 3) if isinstance(exps.get("repeat_target", 3), int) else 3
    # experiment-runner programlı deneyleri `--until-target` ile repeat_target kez çalıştırabilir.
    total = sum((allowed.get(s) or {}).get("timeout_seconds", 0) for s in sched) * repeat
    if total > MAX_EXPERIMENT_BUDGET_SECONDS:
        rep.fail("config/lab.yaml", f"programlı deneylerin en kötü süresi (timeout × repeat_target) {total} sn "
                                    f"> {MAX_EXPERIMENT_BUDGET_SECONDS}")
    for s in sched:
        if s not in allowed:
            rep.fail("config/lab.yaml", f"programlı deney izinli değil: {s}")
    rep.checked.append("config/lab.yaml")
    return cfg


def check_experiment_modules(root: Path, rep: Report) -> None:
    mods = root / "lab" / "experiments" / "modules"
    files = sorted(mods.glob("*.py")) if mods.is_dir() else []
    for f in files:
        try:
            tree = ast.parse(f.read_text(encoding="utf-8"))
        except SyntaxError as e:
            rep.fail(str(f.relative_to(root)), f"sözdizimi hatası: {e}")
            continue
        for mod, line in _imports(tree):
            if mod.split(".")[0] in EXPERIMENT_FORBIDDEN_IMPORTS:
                rep.fail(f"{f.relative_to(root)}:{line}", f"deney modülünde yasak import: {mod}")
    rep.checked.append(f"{len(files)} deney modülü")


def _triggers(wf: dict) -> dict:
    on = wf.get("on", wf.get(True))  # PyYAML `on` anahtarını True okur
    if isinstance(on, str):
        return {on: None}
    if isinstance(on, list):
        return {k: None for k in on}
    return on or {}


def check_workflows(root: Path, rep: Report, cfg: dict) -> None:
    wdir = root / ".github" / "workflows"
    files = sorted([*wdir.glob("*.yml"), *wdir.glob("*.yaml")]) if wdir.is_dir() else []
    if not files:
        rep.fail(".github/workflows", "workflow bulunamadı")
    allowed = set(((cfg.get("experiments") or {}).get("allowed") or {}))
    for f in files:
        rel = str(f.relative_to(root))
        try:
            wf = yaml.safe_load(f.read_text(encoding="utf-8"))
        except yaml.YAMLError as e:
            rep.fail(rel, f"YAML hatası: {e}")
            continue
        if not isinstance(wf, dict):
            rep.fail(rel, "geçersiz workflow")
            continue
        trig = _triggers(wf)
        if "pull_request_target" in trig:
            rep.fail(rel, "pull_request_target yasak")
        if "concurrency" not in wf:
            rep.fail(rel, "üst düzey concurrency eksik")
        perms = wf.get("permissions")
        # Tek dar istisna (sahibin isteği, 2026-12-01: GitHub Pages mobil paneli): yalnız pages.yml, yalnız Pages
        # dağıtımı için resmî yetkiler; repo içeriğine yazma YOK. Başka dosyada ya da başka yetkiyle reddedilir.
        if f.stem == "pages" and perms == PAGES_PERMS:
            perms = {"contents": "read"}
            bad = [s.get("uses") for j in (wf.get("jobs") or {}).values() if isinstance(j, dict)
                   for s in (j.get("steps") or []) if isinstance(s, dict) and s.get("uses")
                   and str(s.get("uses")).split("@")[0] not in PAGES_ACTIONS]
            if bad:
                rep.fail(rel, f"Pages workflow'unda izinsiz action: {bad}")
        if perms is None:
            rep.fail(rel, "üst düzey permissions eksik (en az yetki)")
        elif perms == "write-all" or (isinstance(perms, dict) and any(
                v == "write" for k, v in perms.items() if k != "contents")):
            rep.fail(rel, f"gereğinden geniş yetki: {perms}")
        jobs = wf.get("jobs") or {}
        if not jobs:
            rep.fail(rel, "job yok")
        for jid, job in jobs.items():
            w = f"{rel} [{jid}]"
            if not isinstance(job, dict):
                rep.fail(w, "geçersiz job")
                continue
            if job.get("runs-on") != RUNNER:
                rep.fail(w, f"runs-on {job.get('runs-on')!r} — yalnız {RUNNER}")
            tm = job.get("timeout-minutes")
            if not isinstance(tm, int) or not 1 <= tm <= MAX_JOB_MINUTES:
                rep.fail(w, f"timeout-minutes {tm!r} — 1..{MAX_JOB_MINUTES} olmalı")
            if "strategy" in job:
                rep.fail(w, "matrix/strategy yasak (dakika tüketimini katlar)")
            if "permissions" in job:
                rep.fail(w, "job düzeyinde permissions yerine üst düzey kullanılmalı")
            for i, step in enumerate(job.get("steps") or [], 1):
                run = step.get("run") if isinstance(step, dict) else None
                if not isinstance(run, str):
                    continue
                if INJECTION.search(run):
                    rep.fail(f"{w} adım {i}", "run içinde doğrudan ${{ inputs/github.event }} — env ile geçirin")
                if RAW_GIT_WRITE.search(run):
                    rep.fail(f"{w} adım {i}", "git commit/push yalnız scripts/commit_data.sh ile yapılır")
        if f.stem == "experiment-runner":
            wd = trig.get("workflow_dispatch") or {}
            opts = (((wd.get("inputs") or {}).get("experiment") or {}).get("options")) or []
            if set(opts) - {"scheduled"} != allowed:
                rep.fail(rel, f"deney seçenekleri {sorted(set(opts) - {'scheduled'})} izinli liste "
                              f"{sorted(allowed)} ile aynı değil")
    rep.checked.append(f"{len(files)} workflow")


def check_gitignore(root: Path, rep: Report) -> None:
    gi = root / ".gitignore"
    lines = gi.read_text(encoding="utf-8").splitlines() if gi.exists() else []
    if ".env" not in [ln.strip() for ln in lines]:
        rep.fail(".gitignore", "'.env' satırı yok")
    rep.checked.append(".gitignore")


def run_checks(root: Path) -> Report:
    rep = Report()
    cfg = check_config(root, rep)
    check_experiment_modules(root, rep)
    check_workflows(root, rep, cfg)
    check_gitignore(root, rep)
    check_secrets(root, rep)
    check_paid_apis(root, rep)
    return rep


def bot_diff_violations(paths: list[str]) -> list[str]:
    return [p for p in paths if p and not p.startswith(BOT_PATHS)]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="SAVRAN güvenlik ve kural denetimi")
    ap.add_argument("--root", default=str(Path(__file__).resolve().parent.parent))
    ap.add_argument("--bot-diff", action="store_true",
                    help="Staged değişikliklerin yalnız research/ ve reports/ altında olduğunu doğrula")
    a = ap.parse_args(argv)
    root = Path(a.root).resolve()

    if a.bot_diff:
        out = subprocess.run(["git", "diff", "--cached", "--name-only"], cwd=root,
                             capture_output=True, text=True, check=True).stdout.splitlines()
        bad = bot_diff_violations(out)
        if bad:
            print("REDDEDİLDİ: otomasyon yalnız research/ ve reports/ altını değiştirebilir:")
            for b in bad:
                print(f"  ✗ {b}")
            return 1
        print(f"✓ Bot değişikliği kapsam içinde ({len(out)} dosya).")
        return 0

    rep = run_checks(root)
    print("Denetlenen: " + ", ".join(rep.checked))
    if rep.violations:
        print(f"\n{len(rep.violations)} İHLAL:")
        for v in rep.violations:
            print(f"  ✗ {v}")
        return 1
    print("✓ Güvenlik denetimi temiz.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
