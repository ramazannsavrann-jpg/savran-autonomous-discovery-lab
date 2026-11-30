import json

from conftest import FIX
from lab.classify import classify, score
from lab.records import Record, keys, norm_title
from lab.sources import arxiv, crossref


def test_same_paper_from_arxiv_and_crossref_shares_key():
    a = arxiv.parse((FIX / "arxiv.xml").read_bytes(), "preprint")[0]
    c = crossref.parse(json.loads((FIX / "crossref.json").read_text()), "indexed-publication")[0]
    assert set(keys(a)) & set(keys(c))  # DOI (büyük/küçük harf duyarsız) ve başlık eşleşir


def test_arxiv_version_ignored():
    r1 = Record("arxiv", "preprint", "x", "u", None, arxiv_id="2611.00001v1")
    r2 = Record("arxiv", "preprint", "y", "u", None, arxiv_id="2611.00001v3")
    assert "arxiv:2611.00001" in keys(r1) and "arxiv:2611.00001" in keys(r2)


def test_short_titles_do_not_produce_title_key():
    assert not any(k.startswith("title:") for k in keys(Record("crossref", "p", "Intro", "u", None)))


def test_norm_title_unicode():
    assert norm_title("Çok  Hızlı—Algoritma!") == "cok hizli algoritma"


def test_score_and_classify(lab):
    a = arxiv.parse((FIX / "arxiv.xml").read_bytes(), "preprint")
    assert score("an ASIC accelerator", ["asic", "accelerator", "gpu"]) == 2
    rel = classify(a[0], lab.projects, origin="ai-saasavran")
    assert rel["virtual-chip"] >= 2          # çapraz fırsat
    assert "ai-saasavran" in rel             # soran proje her zaman eklenir
    unrel = classify(a[1], lab.projects, origin="mathematical-discovery")
    assert list(unrel) == ["mathematical-discovery"]
