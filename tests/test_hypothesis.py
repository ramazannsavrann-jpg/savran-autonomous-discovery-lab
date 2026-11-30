import datetime as dt
import json

import pytest
import yaml

from lab import hypothesis


def _fill(doc):
    for k in ("problem", "current_method", "proposed_method", "rationale", "expected_advantage",
              "success_criterion", "experiment_method"):
        doc[k] = "dolu"
    doc["failure_modes"] = ["ölçüm gürültüsü"]
    doc["algorithm"] = {"definition": "f(x)", "pseudocode": "for ...", "prototype": "sieve_compare"}
    return doc


def test_new_draft_is_valid_and_numbered(lab):
    p1 = hypothesis.new(lab, "mathematical-discovery", "Daha hızlı elek", today=dt.date(2026, 11, 30))
    p2 = hypothesis.new(lab, "mathematical-discovery", "İkinci fikir")
    assert p1.name.startswith("H-mathematical-discovery-001-") and "002" in p2.name
    assert hypothesis.validate_all(lab) == {}
    with pytest.raises(ValueError):
        hypothesis.new(lab, "yok", "x")


def test_non_draft_requires_all_fields(lab):
    allowed = set(lab.config["experiments"]["allowed"])
    p = hypothesis.new(lab, "virtual-chip", "x")
    doc = yaml.safe_load(p.read_text())
    doc["status"] = "proposed"
    errs = hypothesis.validate_doc(doc, allowed)
    assert any("problem" in e for e in errs) and any("algorithm.definition" in e for e in errs)
    assert hypothesis.validate_doc(_fill(doc), allowed) == []


@pytest.mark.parametrize("change, msg", [
    ({"status": "kesin"}, "geçersiz durum"),
    ({"evidence_class": "Z"}, "geçersiz kanıt"),
    ({"status": "supported", "evidence_class": "D"}, "A, B veya C"),
])
def test_invalid_values(lab, change, msg):
    doc = _fill(yaml.safe_load(hypothesis.new(lab, "virtual-chip", "x").read_text()))
    doc.update(change)
    assert any(msg in e for e in hypothesis.validate_doc(doc, set(lab.config["experiments"]["allowed"])))


def test_prototype_must_be_allowed_experiment(lab):
    doc = _fill(yaml.safe_load(hypothesis.new(lab, "virtual-chip", "x").read_text()))
    doc["algorithm"]["prototype"] = "rm_rf"
    assert any("izinli deney değil" in e for e in hypothesis.validate_doc(doc, {"sieve_compare"}))


def test_validate_all_detects_duplicates_and_bad_yaml(lab):
    p = hypothesis.new(lab, "virtual-chip", "x")
    (p.parent / "kopya.yaml").write_text(p.read_text())
    (p.parent / "bozuk.yaml").write_text("a: [", encoding="utf-8")
    errs = hypothesis.validate_all(lab)
    assert any("tekrarlanan id" in e for es in errs.values() for e in es)
    assert any("YAML hatası" in e for es in errs.values() for e in es)


def test_inputs_top_records(lab):
    day = dt.date(2026, 11, 30)
    d = lab.root / "research" / "inbox" / "2026-11-29"
    d.mkdir(parents=True)
    (d / "virtual-chip.json").write_text(json.dumps([
        {"title": "düşük", "projects": {"virtual-chip": 1}},
        {"title": "yüksek", "projects": {"virtual-chip": 9}}]))
    got = hypothesis.inputs(lab, "virtual-chip", days=7, top=1, today=day)
    assert [r["title"] for r in got] == ["yüksek"]
    assert hypothesis.inputs(lab, "virtual-chip", days=1, today=day) == []
