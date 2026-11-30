#!/usr/bin/env python3
"""SAVRAN laboratuvarı güvenlik ve kural denetimi (ağsız, bağımlılık: PyYAML).

Denetlenenler:
  1. Sır/anahtar sızıntısı (GitHub, AWS, Anthropic, OpenAI, Google anahtarları, özel anahtar blokları)
  2. Ücretli API kullanımı (anthropic/openai SDK importları ve API adresleri) — sıfır bütçe kuralı
  3. GitHub Actions workflow kuralları:
       - en üstte `concurrency` ve `permissions` tanımlı
       - her job: `runs-on: ubuntu-latest`, `timeout-minutes` <= 10
       - `pull_request_target` yasak
       - `run:` içinde doğrudan `${{ inputs.* }}` / `github.event.*` kullanımı yasak (komut enjeksiyonu)
       - experiment-runner seçenekleri config izin listesiyle aynı
  4. config/lab.yaml: bütçe 0, ücretli API kapalı, deney süre sınırları, izin listesi ↔ kod uyumu

Kullanım: python scripts/security_check.py [--root KÖK]
Çıkış kodu: 0 = temiz, 1 = ihlal var.
"""

from __future__ import annotations

import argparse
import ast
import re
import sys
from pathlib import Path

import yaml

MAX_TIMEOUT_MINUTES = 10
ALLOWED_RUNNER = "ubuntu-latest"

SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", "data", "lab-data", ".venv", "node_modules"}
TEXT_SUFFIXES = {".py", ".yml", ".yaml", ".md", ".txt", ".toml", ".json", ".sh", ".cfg", ".ini", ""}

SECRET_PATTERNS = {
    "GitHub token": re.compile(r"\b(ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{36}\b|\bgithub_pat_[A-Za-z0-9_]{40,}"),
    "AWS erişim anahtarı": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    "Anthropic API anahtarı": re.compile(r"\bsk-ant-[A-Za-z0-9_\-]{20,}"),
    "OpenAI API anahtarı": re.compile(r"\bsk-(proj-)?[A-Za-z0-9]{32,}"),
    "Google API anahtarı": re.compile(r"\bAIza[0-9A-Za-z_\-]{35}\b"),
    "Slack token": re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}"),
    "Özel anahtar bloğu": re.compile(r"-----BEGIN (RSA |EC |OPENSSH |DSA |PGP )?PRIVATE KEY-----"),
}

PAID_MODULES = {"anthropic", "openai", "cohere", "mistralai", "google.generativeai", "replicate"}
PAID_HOSTS = re.compile(r"api\.anthropic\.com|api\.openai\.com|generativelanguage\.googleapis\.com"
                        r"|api\.cohere\.ai|api\.mistral\.ai|api\.replicate\.com")
INJECTION = re.compile(r"\$\{\{\s*(inputs\.|github\.event\.|github\.head_ref)")


class Report:
    def __init__(self) -> None:
        self.violations: list[str] = []
        self.checked: list[str] = []

    def fail(self, where: str, msg: str) -> None:
        self.violations.append(f"{where}: {msg}")


def iter_files(root: Path):
    for p in sorted(root.rglob("*")):
        if any(part in SKIP_DIRS for part in p.relative_to(root).parts):
            continue
        if p.is_file() and p.suffix in TEXT_SUFFIXES and p.stat().st_size < 2_000_000:
            yield p


def check_secrets(root: Path, rep: Report) -> None:
    self_path = Path(__file__).resolve()
    for p in iter_files(root):
        if p.resolve() == self_path:
            continue  # desenlerin kendisi
        try:
            text = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for name, pat in SECRET_PATTERNS.items():
            for m in pat.finditer(text):
                line = text.count("\n", 0, m.start()) + 1
                rep.fail(f"{p.relative_to(root)}:{line}", f"olası sızıntı: {name}")
    rep.checked.append("sır taraması")


def check_paid_apis(root: Path, rep: Report) -> None:
    self_path = Path(__file__).resolve()
    for p in iter_files(root):
        rel = p.relative_to(root)
        if p.resolve() == self_path or rel.parts[0] in {"docs", "tests"} or p.suffix == ".md":
            continue  # belgeler ve testler yasağı anlatabilir
        text = p.read_text(encoding="utf-8", errors="ignore")
        if PAID_HOSTS.search(text):
            rep.fail(str(rel), "ücretli LLM API adresi bulundu (sıfır bütçe kuralı)")
        if p.suffix == ".py":
            try:
                tree = ast.parse(text)
            except SyntaxError as exc:
                rep.fail(str(rel), f"Python sözdizimi hatası: {exc}")
                continue
            for node in ast.walk(tree):
                names = []
                if isinstance(node, ast.Import):
                    names = [a.name for a in node.names]
                elif isinstance(node, ast.ImportFrom) and node.module:
                    names = [node.module]
                for n in names:
                    if n in PAID_MODULES or n.split(".")[0] in {"anthropic", "openai"}:
                        rep.fail(f"{rel}:{node.lineno}", f"ücretli API SDK importu: {n}")
        if p.name.startswith("requirements") and p.suffix == ".txt":
            for ln in text.splitlines():
                pkg = re.split(r"[<>=!~\[ ;]", ln.strip(), maxsplit=1)[0].lower()
                if pkg in {"anthropic", "openai", "cohere", "mistralai", "google-generativeai"}:
                    rep.fail(str(rel), f"ücretli API bağımlılığı: {pkg}")
    rep.checked.append("ücretli API taraması")


def _on(wf: dict) -> dict:
    # PyYAML 'on' anahtarını True olarak okur.
    on = wf.get("on", wf.get(True))
    if isinstance(on, str):
        return {on: None}
    if isinstance(on, list):
        return {k: None for k in on}
    return on or {}


def check_workflows(root: Path, rep: Report, allowlist: set[str] | None) -> None:
    wdir = root / ".github" / "workflows"
    files = sorted(list(wdir.glob("*.yml")) + list(wdir.glob("*.yaml"))) if wdir.is_dir() else []
    if not files:
        rep.fail(".github/workflows", "workflow bulunamadı")
    for f in files:
        rel = str(f.relative_to(root))
        text = f.read_text(encoding="utf-8")
        try:
            wf = yaml.safe_load(text)
        except yaml.YAMLError as exc:
            rep.fail(rel, f"YAML hatası: {exc}")
            continue
        if not isinstance(wf, dict):
            rep.fail(rel, "geçersiz workflow")
            continue
        triggers = _on(wf)
        if "pull_request_target" in triggers:
            rep.fail(rel, "pull_request_target yasak")
        if "concurrency" not in wf:
            rep.fail(rel, "üst düzey concurrency eksik")
        if "permissions" not in wf:
            rep.fail(rel, "üst düzey permissions eksik (en az yetki ilkesi)")
        elif wf["permissions"] in ("write-all",):
            rep.fail(rel, "permissions: write-all yasak")
        jobs = wf.get("jobs") or {}
        if not jobs:
            rep.fail(rel, "job yok")
        for jid, job in jobs.items():
            where = f"{rel} [{jid}]"
            if not isinstance(job, dict):
                rep.fail(where, "geçersiz job")
                continue
            if job.get("runs-on") != ALLOWED_RUNNER:
                rep.fail(where, f"runs-on '{job.get('runs-on')}' — yalnız {ALLOWED_RUNNER}")
            tm = job.get("timeout-minutes")
            if not isinstance(tm, int) or not (1 <= tm <= MAX_TIMEOUT_MINUTES):
                rep.fail(where, f"timeout-minutes {tm!r} — 1..{MAX_TIMEOUT_MINUTES} olmalı")
            if "strategy" in job:
                rep.fail(where, "matrix/strategy kullanımı dakika tüketimini katlar; yasak")
            for i, step in enumerate(job.get("steps") or []):
                run = step.get("run") if isinstance(step, dict) else None
                if isinstance(run, str) and INJECTION.search(run):
                    rep.fail(f"{where} adım {i + 1}",
                             "run içinde doğrudan ${{ inputs/github.event }} — env üzerinden geçirin")
        if f.stem == "experiment-runner" and allowlist is not None:
            wd = triggers.get("workflow_dispatch") or {}
            opts = (((wd.get("inputs") or {}).get("experiment") or {}).get("options")) or []
            if set(opts) - {"all"} != allowlist:
                rep.fail(rel, f"experiment seçenekleri {sorted(set(opts) - {'all'})} "
                              f"izin listesiyle {sorted(allowlist)} aynı değil")
    rep.checked.append(f"{len(files)} workflow")


def check_config(root: Path, rep: Report) -> set[str] | None:
    p = root / "config" / "lab.yaml"
    if not p.is_file():
        rep.fail("config/lab.yaml", "bulunamadı")
        return None
    raw = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
    budget = raw.get("budget") or {}
    if budget.get("monthly_usd") != 0:
        rep.fail("config/lab.yaml", "budget.monthly_usd 0 olmalı")
    if budget.get("paid_apis_allowed") is not False:
        rep.fail("config/lab.yaml", "budget.paid_apis_allowed false olmalı")
    allow = ((raw.get("experiments") or {}).get("allowlist")) or {}
    total = 0
    for k, v in allow.items():
        t = (v or {}).get("timeout_seconds")
        if not isinstance(t, int) or not 1 <= t <= 300:
            rep.fail("config/lab.yaml", f"{k}: timeout_seconds 1..300 olmalı")
        else:
            total += t
    if total > 480:
        rep.fail("config/lab.yaml", f"deney süre toplamı {total} sn > 480 (10 dk workflow sınırı)")

    exp_py = root / "lab" / "experiments.py"
    if exp_py.is_file():
        tree = ast.parse(exp_py.read_text(encoding="utf-8"))
        registry: set[str] = set()
        for node in ast.walk(tree):
            target = getattr(node, "target", None) or (getattr(node, "targets", None) or [None])[0]
            if isinstance(target, ast.Name) and target.id == "REGISTRY" and isinstance(node.value, ast.Dict):
                registry = {k.value for k in node.value.keys if isinstance(k, ast.Constant)}
        missing = set(allow) - registry
        if missing:
            rep.fail("config/lab.yaml", f"izin listesinde olup kodda olmayan deney: {sorted(missing)}")
    rep.checked.append("config/lab.yaml")
    return set(allow)


def run_checks(root: Path) -> Report:
    rep = Report()
    allow = check_config(root, rep)
    check_workflows(root, rep, allow)
    check_secrets(root, rep)
    check_paid_apis(root, rep)
    return rep


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default=str(Path(__file__).resolve().parent.parent))
    args = ap.parse_args(argv)
    rep = run_checks(Path(args.root).resolve())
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
