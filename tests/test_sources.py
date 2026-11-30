import json

from conftest import FIX
from lab.sources import arxiv, crossref, github


def test_arxiv_parse():
    recs = arxiv.parse((FIX / "arxiv.xml").read_bytes(), "preprint", "q")
    assert len(recs) == 2
    r = recs[0]
    assert r.title == "A Systolic Array Accelerator for SHA-256 with RTL Synthesis"
    assert r.url == "https://arxiv.org/abs/2611.00001v2"
    assert r.arxiv_id == "2611.00001v2" and r.doi == "10.1234/example.2026.1"
    assert r.published == "2026-11-29" and r.authors == ["Ada Lovelace", "Alan Turing"]
    assert recs[1].doi is None


def test_arxiv_error_entry_skipped():
    assert arxiv.parse((FIX / "arxiv_error.xml").read_bytes(), "preprint") == []


def test_crossref_parse():
    recs = crossref.parse(json.loads((FIX / "crossref.json").read_text()), "indexed-publication")
    assert [r.doi for r in recs] == ["10.1234/EXAMPLE.2026.1", "10.5555/other"]  # başlıksız atlanır
    assert recs[0].summary == "Same paper as the arXiv preprint."  # JATS etiketi temizlenir
    assert recs[0].published == "2026-11" and recs[1].published == "2025"
    assert recs[1].authors == ["Hopper"]


def test_github_parse():
    (r,) = github.parse(json.loads((FIX / "github.json").read_text()), "open-source-code")
    assert r.title == "example/sha256-asic-verilog" and r.published == "2026-11-20"
    assert "★42" in r.summary and "MIT" in r.summary
