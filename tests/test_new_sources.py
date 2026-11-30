import json

import pytest

from conftest import FIX, FakeClient
from lab import research
from lab.records import keys
from lab.sources import feeds, huggingface, openalex, zenodo


def test_openalex_parse_and_abstract():
    recs = openalex.parse(json.loads((FIX / "openalex.json").read_text()), "indexed-publication", "q")
    assert len(recs) == 1  # başlıksız atlanır
    r = recs[0]
    assert r.summary == "Faster kernels by 3.1x faster"
    assert r.doi and not r.doi.startswith("https://") and r.meta["cited_by_count"] == 5
    assert r.meta["venue"] == "ASPLOS" and r.published == "2027-04-10"
    assert any(k.startswith("doi:") for k in keys(r))


def test_openalex_abstract_empty():
    assert openalex.abstract(None) == "" and openalex.abstract({"b": [1], "a": [0]}) == "a b"


def test_zenodo_parse():
    (r,) = zenodo.parse(json.loads((FIX / "zenodo.json").read_text()), "open-dataset")
    assert r.title.startswith("Koios") and r.summary == "Koios is a benchmark suite for FPGA architecture."
    assert r.meta == {"resource_type": "dataset", "downloads": 64, "license": "cc-by-4.0"}
    assert r.url.startswith("https://zenodo.org/records/")


def test_huggingface_parse_and_query_validation():
    (r,) = huggingface.parse(json.loads((FIX / "hf_models.json").read_text()), "model", "model-hub")
    assert r.url == "https://huggingface.co/org/verilog-coder" and r.meta["license"] == "apache-2.0"
    (d,) = huggingface.parse([{"id": "u/ds"}], "dataset", "model-hub")
    assert d.url == "https://huggingface.co/datasets/u/ds"
    with pytest.raises(ValueError):
        huggingface.search(FakeClient(), {"url": "https://huggingface.co/api"}, "verilog", 5)
    assert any(k.startswith("url:") for k in keys(r))


def test_feed_rss_and_atom():
    rss = feeds.parse((FIX / "feed_rss.xml").read_bytes(), "official-doc", "https://riscv.org/feed/")
    assert [r.title for r in rss][:2] == ["RISC-V vector extension ratified for accelerator designs",
                                          "Company picnic photos"]
    assert len(rss) == 2  # http bağlantı atlanır
    assert rss[0].published == "2026-11-30" and rss[0].summary == "New hardware spec"
    atom = feeds.parse((FIX / "feed_atom.xml").read_bytes(), "official-doc", "https://blog.rust-lang.org/feed.xml")
    assert [a.url for a in atom] == ["https://blog.rust-lang.org/2026/11/30/x.html", "https://blog.rust-lang.org/y.html"]
    assert atom[1].published == "2026-11-01" and atom[0].authors == ["blog.rust-lang.org"]


def test_scan_with_all_sources_filters_irrelevant_feed_items(lab):
    c = FakeClient()
    st = research.scan(lab, client=c, only_project="virtual-chip")
    assert st["errors"] == []
    assert c.count == sum(len(q) for q in lab.projects["virtual-chip"].queries.values())
    inbox = json.loads(next((lab.root / "research" / "inbox").rglob("virtual-chip.json")).read_text())
    titles = {r["title"] for r in inbox}
    assert "RISC-V vector extension ratified for accelerator designs" in titles
    assert "Company picnic photos" not in titles  # anahtar kelime yok → elendi
    assert st["filtered"] >= 1
    assert {r["source"] for r in inbox} >= {"openalex", "zenodo", "huggingface", "feed", "arxiv"}
