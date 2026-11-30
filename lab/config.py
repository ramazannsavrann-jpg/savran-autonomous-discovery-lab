"""Ayar ve proje tanımlarını yükler, doğrular."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml


class ConfigError(Exception):
    pass


@dataclass
class Project:
    id: str
    name: str
    goal: str
    queries: dict
    keywords: list
    repo: str | None = None
    competitors: list = field(default_factory=list)


@dataclass
class Lab:
    root: Path
    config: dict
    projects: dict = field(default_factory=dict)

    @property
    def budget(self) -> dict:
        return self.config["budget"]

    def path(self, *parts: str) -> Path:
        return self.root.joinpath(*parts)


def find_root(start: Path | None = None) -> Path:
    p = (start or Path.cwd()).resolve()
    for cand in [p, *p.parents]:
        if (cand / "config" / "lab.yaml").exists():
            return cand
    raise ConfigError("config/lab.yaml bulunamadı")


def load(root: Path | None = None) -> Lab:
    root = Path(root) if root else find_root()
    cfg = yaml.safe_load((root / "config" / "lab.yaml").read_text(encoding="utf-8"))
    _validate_config(cfg)
    lab = Lab(root=root, config=cfg)
    for f in sorted((root / "projects").glob("*.yaml")):
        data = yaml.safe_load(f.read_text(encoding="utf-8"))
        proj = _validate_project(data, f.name)
        if proj.id in lab.projects:
            raise ConfigError(f"aynı proje kimliği iki kez: {proj.id}")
        lab.projects[proj.id] = proj
    for name, exp in cfg["experiments"]["allowed"].items():
        if exp["project"] not in lab.projects:
            raise ConfigError(f"deney {name}: bilinmeyen proje {exp['project']}")
    return lab


def _validate_config(cfg: dict) -> None:
    if not isinstance(cfg, dict):
        raise ConfigError("lab.yaml boş veya bozuk")
    b = cfg.get("budget") or {}
    if b.get("paid_apis_allowed") is not False:
        # Bütçe kuralı: bu değer kod tarafından asla true kabul edilmez.
        raise ConfigError("budget.paid_apis_allowed false olmalı (sıfır bütçe kuralı)")
    for k in ("max_results_per_query", "max_queries_per_run", "request_delay_seconds", "http_timeout_seconds"):
        if not isinstance(b.get(k), (int, float)) or b[k] <= 0:
            raise ConfigError(f"budget.{k} pozitif sayı olmalı")
    if b["request_delay_seconds"] < 3:
        raise ConfigError("request_delay_seconds en az 3 olmalı (arXiv kullanım kuralı)")
    exps = (cfg.get("experiments") or {}).get("allowed")
    if not isinstance(exps, dict) or not exps:
        raise ConfigError("experiments.allowed boş")
    for name, e in exps.items():
        if not name.isidentifier():
            raise ConfigError(f"geçersiz deney adı: {name}")
        if not (0 < e.get("timeout_seconds", 0) <= 600):
            raise ConfigError(f"{name}: timeout_seconds 1–600 olmalı")
        if not (0 < e.get("memory_mb", 0) <= 2048):
            raise ConfigError(f"{name}: memory_mb 1–2048 olmalı")
    rt = cfg["experiments"].get("repeat_target", 3)
    if not isinstance(rt, int) or not 1 <= rt <= 10:
        raise ConfigError("experiments.repeat_target 1–10 arası tam sayı olmalı")
    for s in cfg["experiments"].get("scheduled", []):
        if s not in exps:
            raise ConfigError(f"programlı deney izinli listede değil: {s}")


def _validate_project(d: dict, fname: str) -> Project:
    if not isinstance(d, dict):
        raise ConfigError(f"{fname}: boş")
    for k in ("id", "name", "goal", "queries", "keywords"):
        if not d.get(k):
            raise ConfigError(f"{fname}: '{k}' eksik")
    if fname != f"{d['id']}.yaml":
        raise ConfigError(f"{fname}: dosya adı id ile aynı olmalı ({d['id']}.yaml)")
    comps = d.get("competitors") or []
    if not isinstance(comps, list):
        raise ConfigError(f"{fname}: competitors liste olmalı")
    for c in comps:
        if not isinstance(c, dict) or not c.get("name") or not (c.get("github") or c.get("huggingface")):
            raise ConfigError(f"{fname}: rakip girdisinde name ve github/huggingface gerekli: {c!r}")
        for key in ("github", "huggingface"):
            if c.get(key) and not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", c[key]):
                raise ConfigError(f"{fname}: geçersiz {key} adı: {c[key]!r}")
    return Project(id=d["id"], name=d["name"], goal=d["goal"].strip(), queries=d["queries"],
                   keywords=[k.lower() for k in d["keywords"]], repo=d.get("repo"), competitors=comps)
