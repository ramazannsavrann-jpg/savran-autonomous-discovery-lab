"""config/lab.yaml yükleme ve doğrulama."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CONFIG = REPO_ROOT / "config" / "lab.yaml"

MAX_EXPERIMENT_TIMEOUT = 300
MAX_TOTAL_TIMEOUT = 480


class ConfigError(ValueError):
    """Yapılandırma geçersiz."""


@dataclass(frozen=True)
class ExperimentSpec:
    id: str
    description: str
    timeout_seconds: int
    params: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class Query:
    id: str
    query: str


@dataclass(frozen=True)
class LabConfig:
    name: str
    version: str
    monthly_usd: float
    paid_apis_allowed: bool
    max_results_per_query: int
    request_delay_seconds: float
    keywords: tuple[str, ...]
    queries: tuple[Query, ...]
    experiments: dict[str, ExperimentSpec]
    path: Path


def _require(cond: bool, msg: str, errors: list[str]) -> None:
    if not cond:
        errors.append(msg)


def parse_config(raw: Any, path: Path = DEFAULT_CONFIG) -> LabConfig:
    errors: list[str] = []
    if not isinstance(raw, dict):
        raise ConfigError("Yapılandırma bir YAML sözlüğü olmalı.")

    lab = raw.get("lab") or {}
    budget = raw.get("budget") or {}
    research = raw.get("research") or {}
    exps = (raw.get("experiments") or {}).get("allowlist")

    monthly = budget.get("monthly_usd")
    _require(monthly == 0, "budget.monthly_usd 0 olmalı (sıfır bütçe kuralı).", errors)
    _require(budget.get("paid_apis_allowed") is False,
             "budget.paid_apis_allowed false olmalı.", errors)

    queries_raw = research.get("queries") or []
    _require(isinstance(queries_raw, list) and len(queries_raw) > 0,
             "research.queries boş olamaz.", errors)
    queries: list[Query] = []
    seen_q: set[str] = set()
    for q in queries_raw if isinstance(queries_raw, list) else []:
        if not isinstance(q, dict) or not q.get("id") or not q.get("query"):
            errors.append(f"Geçersiz sorgu girdisi: {q!r}")
            continue
        if q["id"] in seen_q:
            errors.append(f"Yinelenen sorgu id: {q['id']}")
        seen_q.add(q["id"])
        queries.append(Query(str(q["id"]), str(q["query"])))

    max_results = research.get("max_results_per_query", 10)
    _require(isinstance(max_results, int) and 1 <= max_results <= 50,
             "research.max_results_per_query 1..50 aralığında olmalı.", errors)
    delay = research.get("request_delay_seconds", 3)
    _require(isinstance(delay, (int, float)) and delay >= 3,
             "research.request_delay_seconds >= 3 olmalı (arXiv kuralı).", errors)

    experiments: dict[str, ExperimentSpec] = {}
    if not isinstance(exps, dict) or not exps:
        errors.append("experiments.allowlist boş olamaz.")
    else:
        total = 0
        for exp_id, spec in exps.items():
            if not isinstance(spec, dict):
                errors.append(f"Deney {exp_id}: sözlük olmalı.")
                continue
            t = spec.get("timeout_seconds")
            if not isinstance(t, int) or not (1 <= t <= MAX_EXPERIMENT_TIMEOUT):
                errors.append(
                    f"Deney {exp_id}: timeout_seconds 1..{MAX_EXPERIMENT_TIMEOUT} olmalı.")
                continue
            params = spec.get("params") or {}
            if not isinstance(params, dict):
                errors.append(f"Deney {exp_id}: params sözlük olmalı.")
                continue
            total += t
            experiments[str(exp_id)] = ExperimentSpec(
                id=str(exp_id),
                description=str(spec.get("description", "")),
                timeout_seconds=t,
                params=params,
            )
        _require(total <= MAX_TOTAL_TIMEOUT,
                 f"Deney timeout toplamı {total} > {MAX_TOTAL_TIMEOUT} sn.", errors)

    if errors:
        raise ConfigError("\n".join(errors))

    return LabConfig(
        name=str(lab.get("name", "SAVRAN Lab")),
        version=str(lab.get("version", "0.1")),
        monthly_usd=monthly,
        paid_apis_allowed=False,
        max_results_per_query=max_results,
        request_delay_seconds=float(delay),
        keywords=tuple(str(k).lower() for k in research.get("keywords") or []),
        queries=tuple(queries),
        experiments=experiments,
        path=path,
    )


def load_config(path: str | os.PathLike[str] | None = None) -> LabConfig:
    p = Path(path) if path else DEFAULT_CONFIG
    if not p.is_file():
        raise ConfigError(f"Yapılandırma dosyası bulunamadı: {p}")
    with p.open(encoding="utf-8") as fh:
        raw = yaml.safe_load(fh)
    return parse_config(raw, p)


def resolve_data_dir(cli_value: str | None = None) -> Path:
    """Veri klasörü: --data-dir > LAB_DATA_DIR > <repo>/data."""
    value = cli_value or os.environ.get("LAB_DATA_DIR")
    return Path(value).resolve() if value else (REPO_ROOT / "data")
