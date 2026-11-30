import datetime as dt
import json

import pytest

from conftest import FakeClient
from lab import research
from lab.http import BudgetExceeded, Client

DAY = dt.date(2026, 11, 25)


def test_scan_writes_inbox_index_and_log(lab):
    c = FakeClient()
    st = research.scan(lab, client=c, today=DAY, only_project="virtual-chip")
    assert c.count == 8 and st["requests"] == 8
    # 2 arXiv + 2 Crossref + 1 GitHub benzersiz; Crossref'teki aynı makale tekrar sayılır
    assert st["new"] == 4
    assert st["duplicates"] == st["fetched"] - 4
    inbox = lab.root / "research" / "inbox" / DAY.isoformat()
    assert (inbox / "virtual-chip.json").exists() and (inbox / "virtual-chip.md").exists()
    log = (lab.root / "research" / "scan-log.jsonl").read_text().splitlines()
    assert json.loads(log[-1])["new"] == 4


def test_second_scan_finds_only_duplicates(lab):
    research.scan(lab, client=FakeClient(), today=DAY, only_project="virtual-chip")
    st = research.scan(lab, client=FakeClient(), today=DAY + dt.timedelta(days=1), only_project="virtual-chip")
    assert st["new"] == 0 and st["duplicates"] == st["fetched"]


def test_source_error_does_not_stop_scan(lab):
    st = research.scan(lab, client=FakeClient(fail={"crossref"}), today=DAY, only_project="virtual-chip")
    assert len(st["errors"]) == 2 and all(e["source"] == "crossref" for e in st["errors"])
    assert st["new"] == 3


def test_budget_stops_scan_and_still_saves(lab):
    st = research.scan(lab, client=FakeClient(max_requests=3), today=DAY)
    assert st["requests"] == 3
    assert any("istek sınırı" in e["error"] for e in st["errors"])
    assert (lab.root / "research" / "index.json").exists()


def test_only_source_filter(lab):
    c = FakeClient()
    research.scan(lab, client=c, today=DAY, only_source="github")
    assert c.count == sum(len(p.queries.get("github", [])) for p in lab.projects.values())
    assert all("github" in u for u, _ in c.calls)


def test_http_client_rules():
    sleeps = []
    cl = Client(max_requests=1, delay=3, timeout=1, sleep=sleeps.append)
    with pytest.raises(ValueError, match="https"):
        cl.get("http://export.arxiv.org/api/query")
    cl.count = 1
    with pytest.raises(BudgetExceeded):
        cl.get("https://export.arxiv.org/api/query")


def test_http_client_cannot_reach_network_in_tests():
    from conftest import NetworkBlocked
    with pytest.raises(NetworkBlocked):
        Client(5, 3, 2).get("https://export.arxiv.org/api/query", {"search_query": "x"})
