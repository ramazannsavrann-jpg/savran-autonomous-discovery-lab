"""Ortak test araçları. Tüm testler AĞSIZ çalışır: bu süreçte soket bağlantıları engellenir."""
from __future__ import annotations

import json
import shutil
import socket
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
FIX = Path(__file__).resolve().parent / "fixtures"


class NetworkBlocked(RuntimeError):
    pass


@pytest.fixture(autouse=True)
def _no_network(monkeypatch):
    def guard(*a, **k):
        raise NetworkBlocked("testlerde ağ erişimi yasak")
    monkeypatch.setattr(socket.socket, "connect", guard)
    monkeypatch.setattr(socket.socket, "connect_ex", guard)
    monkeypatch.setattr(socket, "create_connection", guard)
    monkeypatch.setattr(socket, "getaddrinfo", guard)


@pytest.fixture
def lab_root(tmp_path) -> Path:
    """Gerçek kod + ayarların, boş araştırma hafızalı geçici kopyası."""
    dst = tmp_path / "lab"
    shutil.copytree(ROOT / "lab", dst / "lab", ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copytree(ROOT / "config", dst / "config")
    shutil.copytree(ROOT / "projects", dst / "projects")
    (dst / "research").mkdir()
    return dst


@pytest.fixture
def lab(lab_root):
    from lab.config import load
    return load(lab_root)


def edit_config(root: Path, fn) -> None:
    p = root / "config" / "lab.yaml"
    cfg = yaml.safe_load(p.read_text(encoding="utf-8"))
    fn(cfg)
    p.write_text(yaml.safe_dump(cfg, allow_unicode=True, sort_keys=False), encoding="utf-8")


class FakeClient:
    """lab.http.Client yerine: URL'ye göre fixture döndürür, istek sayar."""

    def __init__(self, fail: set[str] | None = None, max_requests: int = 1000):
        self.count = 0
        self.calls: list[tuple[str, dict]] = []
        self.fail = fail or set()
        self.max_requests = max_requests

    def _check(self, url, params):  # noqa: D401
        from lab.http import BudgetExceeded
        if self.count >= self.max_requests:
            raise BudgetExceeded("istek sınırı doldu")
        self.count += 1
        self.calls.append((url, params or {}))
        for f in self.fail:
            if f in url:
                raise TimeoutError(f"sahte hata: {f}")

    def get(self, url, params=None, headers=None):
        self._check(url, params)
        if "export.arxiv.org" in url:
            return (FIX / "arxiv.xml").read_bytes()
        return (FIX / "feed_rss.xml").read_bytes()  # RSS/Atom akışları

    def get_json(self, url, params=None, headers=None):
        self._check(url, params)
        for host, fix in (("crossref", "crossref.json"), ("api.github.com", "github.json"),
                          ("openalex", "openalex.json"), ("zenodo", "zenodo.json"),
                          ("huggingface", "hf_models.json")):
            if host in url:
                return json.loads((FIX / fix).read_text())
        raise AssertionError(url)
