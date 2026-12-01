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
    n_queries = sum(len(q) for q in lab.projects["virtual-chip"].queries.values())
    assert c.count == n_queries == st["requests"] == 17
    # arXiv 2 + Crossref 1 (diğeri arXiv'deki makalenin aynısı) + GitHub 1 + OpenAlex 1 + Zenodo 1
    # + HF 2 (model ve veri seti ayrı adres) + akıştan ilgili 1 girdi = 9; ilgisiz akış girdisi elenir
    assert st["new"] == 9
    assert st["duplicates"] + st["new"] + st.get("filtered", 0) == st["fetched"]
    inbox = lab.root / "research" / "inbox" / DAY.isoformat()
    assert (inbox / "virtual-chip.json").exists() and (inbox / "virtual-chip.md").exists()
    log = (lab.root / "research" / "scan-log.jsonl").read_text().splitlines()
    assert json.loads(log[-1])["new"] == 9


def test_second_scan_finds_only_duplicates(lab):
    research.scan(lab, client=FakeClient(), today=DAY, only_project="virtual-chip")
    st = research.scan(lab, client=FakeClient(), today=DAY + dt.timedelta(days=1), only_project="virtual-chip")
    assert st["new"] == 0 and st["duplicates"] + st.get("filtered", 0) == st["fetched"]


def test_source_error_does_not_stop_scan(lab):
    st = research.scan(lab, client=FakeClient(fail={"crossref"}), today=DAY, only_project="virtual-chip")
    assert len(st["errors"]) == 2 and all(e["source"] == "crossref" for e in st["errors"])
    assert st["new"] == 8  # yalnız Crossref'in benzersiz kaydı eksik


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


def test_openalex_key_goes_to_header_only(monkeypatch):
    seen = {}

    class Resp:
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def read(self, n):
            return b"{}"

    def fake_urlopen(req, timeout):
        seen["url"], seen["auth"] = req.full_url, req.get_header("Authorization")
        return Resp()

    import lab.http as h
    monkeypatch.setattr(h.urllib.request, "urlopen", fake_urlopen)
    monkeypatch.setenv("OPENALEX_API_KEY", "gizli123")
    Client(5, 3, 2).get("https://api.openalex.org/works", {"search": "x"})
    assert seen["auth"] == "Bearer gizli123" and "gizli123" not in seen["url"]
    Client(5, 3, 2).get("https://export.arxiv.org/api/query", {"q": "x"})
    assert seen["auth"] is None  # anahtar yalnız OpenAlex'e gider
    monkeypatch.delenv("OPENALEX_API_KEY")
    Client(5, 3, 2).get("https://api.openalex.org/works")
    assert seen["auth"] is None


def test_client_retries_transient_errors(monkeypatch):
    import urllib.error

    import lab.http as h
    calls, sleeps = [], []

    class Resp:
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def read(self, n):
            return b"ok"

    seq = [urllib.error.HTTPError("u", 429, "Too Many", {"Retry-After": "7"}, None), TimeoutError("yavaş"), Resp()]

    def fake(req, timeout):
        calls.append(1)
        x = seq.pop(0)
        if isinstance(x, Exception):
            raise x
        return x

    monkeypatch.setattr(h.urllib.request, "urlopen", fake)
    c = Client(10, 3, 2, sleep=sleeps.append)
    assert c.get("https://export.arxiv.org/api/query") == b"ok"
    assert len(calls) == 3 and c.count == 3 and c.retried == 2
    assert 7.0 in sleeps and 30.0 in sleeps  # Retry-After'a uyuldu, sonra geri çekilme


def test_client_does_not_retry_404_and_respects_budget(monkeypatch):
    import urllib.error

    import lab.http as h

    def fake(req, timeout):
        raise urllib.error.HTTPError("u", 404, "Not Found", {}, None)

    monkeypatch.setattr(h.urllib.request, "urlopen", fake)
    c = Client(10, 3, 2, sleep=lambda s: None)
    with pytest.raises(urllib.error.HTTPError):
        c.get("https://export.arxiv.org/api/query")
    assert c.count == 1

    def fake429(req, timeout):
        raise urllib.error.HTTPError("u", 429, "x", {}, None)

    monkeypatch.setattr(h.urllib.request, "urlopen", fake429)
    c = Client(2, 3, 2, sleep=lambda s: None)
    with pytest.raises(BudgetExceeded):
        c.get("https://export.arxiv.org/api/query")
    assert c.count == 2
