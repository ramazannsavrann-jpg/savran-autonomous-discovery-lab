import datetime as dt
import gzip
import json

from lab import cli, gaps
from lab.store import Store
from test_discovery_engines import FakeOA


def test_store_roundtrip_ttl_and_no_key(lab, monkeypatch):
    monkeypatch.setenv("OPENALEX_API_KEY", "gizli123")
    s = Store(lab.root, "openalex", ttl_days=10, today=dt.date(2026, 12, 1))
    assert s.get("https://x/works", {"a": 1}) is None
    s.put("https://x/works", {"a": 1}, {"v": 5})
    assert s.get("https://x/works", {"a": 1}) == {"v": 5}
    f = next(s.dir.glob("*.json.gz"))
    assert b"gizli123" not in gzip.decompress(f.read_bytes())
    later = Store(lab.root, "openalex", ttl_days=10, today=dt.date(2026, 12, 20))
    assert later.get("https://x/works", {"a": 1}) is None  # süresi doldu


def test_gaps_second_run_uses_store(lab):
    c1 = FakeOA()
    gaps.run(lab, c1, ["alpha"], today=dt.date(2026, 12, 1))
    c2 = FakeOA()
    out = gaps.run(lab, c2, ["alpha"], today=dt.date(2026, 12, 2))
    assert c1.count > 0 and c2.count == 0  # ikinci çalışmada OpenAlex'e hiç gidilmedi
    assert out["store"]["hits"] > 0 and out["store"]["bytes"] > 0
    assert out["seeds"][0]["gaps"][0]["c"] == "gamma"


def test_numeric_budget_hides_keys():
    d = {"api_key": "abc", "user_id": 7, "daily": {"limit_usd": 1.0, "remaining_usd": 0.97}, "email": "x@y"}
    assert cli._numeric_budget(d) == {"daily.limit_usd": 1.0, "daily.remaining_usd": 0.97}


def test_openalex_status_without_key(lab_root, capsys, monkeypatch):
    monkeypatch.delenv("OPENALEX_API_KEY", raising=False)
    assert cli.main(["--root", str(lab_root), "openalex-status"]) == 0
    assert "anahtarsız" in capsys.readouterr().out
