"""Ortak test ayarları. Tüm testler AĞSIZ çalışır: soket bağlantıları engellenir."""

from __future__ import annotations

import socket
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
FIXTURES = Path(__file__).resolve().parent / "fixtures"


class NetworkBlocked(RuntimeError):
    pass


@pytest.fixture(autouse=True)
def _no_network(monkeypatch):
    def guard(*args, **kwargs):
        raise NetworkBlocked("Testlerde ağ erişimi yasak.")

    monkeypatch.setattr(socket.socket, "connect", guard)
    monkeypatch.setattr(socket.socket, "connect_ex", guard)
    monkeypatch.setattr(socket, "create_connection", guard)
    monkeypatch.setattr(socket, "getaddrinfo", guard)


@pytest.fixture
def raw_config() -> dict:
    return yaml.safe_load((ROOT / "config" / "lab.yaml").read_text(encoding="utf-8"))


@pytest.fixture
def make_config(tmp_path, raw_config):
    """Değiştirilmiş bir yapılandırmayı geçici dosyaya yazar ve LabConfig döndürür."""
    from lab.config import load_config

    def _make(mutate=None):
        raw = yaml.safe_load(yaml.safe_dump(raw_config))
        if mutate:
            mutate(raw)
        p = tmp_path / "lab.yaml"
        p.write_text(yaml.safe_dump(raw, allow_unicode=True), encoding="utf-8")
        return load_config(p), p

    return _make


@pytest.fixture
def sample_atom() -> bytes:
    return (FIXTURES / "arxiv_sample.xml").read_bytes()
