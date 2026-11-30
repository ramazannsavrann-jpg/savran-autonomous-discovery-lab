import datetime as dt
import json

import pytest
import yaml

from lab import cli, opportunities as op
from lab import report

DAY = dt.date(2026, 11, 30)


@pytest.mark.parametrize("text, expected", [
    ("the accelerator achieves a 28x speedup in execution time over a baseline", [(28.0, "x", "speed")]),
    ("Crypto-RV achieves 165 times to 1,061 times speedup over baseline cores, 0.8 W power",
     [(165.0, "x", "speed"), (1061.0, "x", "speed")]),
    ("43.7 percent lower time-to-first-token", [(43.7, "%", "speed")]),
    ("2.2 times fewer multiplication and accumulation operations", [(2.2, "x", "resource")]),
    ("improves performance by 41% over RAG baselines", [(41.0, "%", "quality")]),
    ("reduces energy by 12% versus the baseline", [(12.0, "%", "energy")]),
])
def test_extract_claims(text, expected):
    assert [(c["value"], c["unit"], c["metric"]) for c in op.extract_claims(text)] == expected


@pytest.mark.parametrize("text", [
    "each prompt asked 5 times. An LLM visibility tracker",
    "a 3 x 3 x 3 factorial programme",
    "73% of respondents said",
    "a tweezer array with 99.99% fidelity",
    "with only 1.3x runtime overhead",
])
def test_non_claims_ignored(text):
    assert op.extract_claims(text) == []


def _inbox(lab, recs, project="virtual-chip", day=DAY):
    d = lab.root / "research" / "inbox" / day.isoformat()
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{project}.json").write_text(json.dumps(recs), encoding="utf-8")


REC_SHA = {"title": "Faster SHA-256 mining core", "url": "https://arxiv.org/abs/1", "source": "arxiv",
           "reliability": "preprint", "published": "2026-11-01", "projects": {"virtual-chip": 5},
           "summary": "Our design achieves a 3.5x speedup over prior hash cores. Code at github.com/x/y."}
REC_GEN = {"title": "Accelerator for transformers", "url": "https://doi.org/10.1/2", "source": "openalex",
           "reliability": "indexed-publication", "published": "2026-10-01", "projects": {"virtual-chip": 3},
           "summary": "We obtain 40% lower energy than state-of-the-art designs in O(n log n) time.",
           "meta": {"cited_by_count": 31}}
REC_NONE = {"title": "A survey", "url": "https://x/3", "source": "crossref", "reliability": "indexed-publication",
            "projects": {"virtual-chip": 2}, "summary": "We review the field."}


def test_analyse_score_parts():
    a = op.analyse(REC_GEN, "virtual-chip")
    assert a["score_parts"]["impact"] == 5.0  # log2(32)
    assert a["complexity"] == ["O(n log n)"] and "state-of-the-art" in a["novelty"]
    assert a["claims"][0]["metric"] == "energy" and a["evidence_class"] == "E"
    assert op.analyse(REC_SHA, "virtual-chip")["code_available"] is True


def test_find_and_propose(lab):
    _inbox(lab, [REC_SHA, REC_GEN, REC_NONE, REC_SHA])
    res = op.find(lab, days=7, top=10, today=DAY)
    items = res["projects"]["virtual-chip"]
    # GEN: alaka 3 + iddia 2 + karmaşıklık 2 + yenilik 1 + etki 5 = 13; SHA: 5 + 3 + açık kod 2 = 10
    assert [(i["url"], i["score"]) for i in items] == [(REC_GEN["url"], 13.0), (REC_SHA["url"], 10.0)]
    assert REC_NONE["url"] not in {i["url"] for i in items}  # ölçülebilir iddia yok
    assert (lab.root / "research" / "opportunities" / "2026-11-30.json").exists()
    written = op.propose(lab, res, today=DAY)
    assert len(written) == 2
    docs = {d["source"]["url"]: d for d in (yaml.safe_load(p.read_text()) for p in written)}
    sha = docs[REC_SHA["url"]]
    assert sha["experiment"] == {"type": "mevcut-izinli-deney", "name": "sha256d_software",
                                 "command": "python -m lab experiment run sha256d_software --force"}
    assert docs[REC_GEN["url"]]["experiment"]["type"] == "yeni-modul-gerekli"
    assert sha["status"] == "proposed" and sha["evidence_class"] == "E"
    assert op.propose(lab, res, today=DAY) == []  # aynı kaynak tekrar önerilmez


def test_old_records_outside_window(lab):
    _inbox(lab, [REC_SHA], day=DAY - dt.timedelta(days=10))
    assert op.find(lab, days=7, today=DAY)["projects"]["virtual-chip"] == []


def test_report_sections(lab):
    _inbox(lab, [REC_SHA, REC_GEN], day=dt.date(2026, 11, 25))
    res = op.find(lab, days=7, today=dt.date(2026, 11, 26))
    op.propose(lab, res, today=dt.date(2026, 11, 26))
    md = report.render(lab, report.collect(lab, "2026-W48"))
    assert "## Algoritma fırsatları" in md and "Faster SHA-256 mining core" in md
    assert "## Deney önerileri" in md and "sha256d_software" in md and "yeni modül (PR + onay)" in md


def test_cli(lab_root, capsys):
    from lab.config import load
    _inbox(load(lab_root), [REC_SHA], day=dt.date.today())
    assert cli.main(["--root", str(lab_root), "opportunities"]) == 0
    out = capsys.readouterr().out
    assert "Faster SHA-256 mining core" in out and "1 yeni deney önerisi" in out
