import json

import pytest
import yaml

from conftest import edit_config
from lab import cli, discoveries, hypothesis, report, stats
from lab.config import load


def _hist(lab, name, values, runner="github-actions", fp="fp1", metric="speedup", status="ok"):
    d = lab.root / "research" / "results"
    d.mkdir(parents=True, exist_ok=True)
    with (d / f"{name}.jsonl").open("a") as f:
        for i, v in enumerate(values):
            f.write(json.dumps({"id": f"EXP-{runner}-{i}", "experiment": name, "fingerprint": fp, "status": status,
                                "started": f"2026-11-2{i % 10}T00:00:00+00:00", "params": {"n": 1},
                                "metrics": {metric: v, "label": "SW", "elapsed_seconds": 1.0 + i / 100},
                                "environment": {"runner": runner}}) + "\n")


def test_summarize():
    assert not stats.summarize([1.0, 1.1, 0.9])["stable"]  # CV tam %10 → "< %10" değil
    s = stats.summarize([1.0, 1.05, 0.95])
    assert s["n"] == 3 and abs(s["mean"] - 1.0) < 1e-12 and s["enough"] and s["stable"]
    assert not stats.summarize([1.0, 2.0, 3.0])["stable"]  # CV %50
    assert stats.summarize([5.0])["stdev"] is None and not stats.summarize([5.0])["enough"]


def test_groups_split_by_runner_and_skip_failures(lab):
    _hist(lab, "sieve_compare", [2.0, 2.1, 1.9])
    _hist(lab, "sieve_compare", [3.0], runner="local")
    _hist(lab, "sieve_compare", [99.0], status="error")
    gs = stats.groups(lab, "sieve_compare")
    assert [(g["runner"], g["runs"]) for g in gs] == [("github-actions", 3), ("local", 1)]
    assert "label" not in gs[0]["metrics"]  # metin metrik atlanır


def test_regression_flag(lab):
    _hist(lab, "sieve_compare", [2.0, 2.02, 1.98, 2.01, 1.2])  # büyük değer iyi → son ölçüm çok düşük
    m = stats.groups(lab, "sieve_compare")[0]["metrics"]
    assert m["speedup"]["regression"] is True
    assert stats.lower_is_better("elapsed_seconds") and not stats.lower_is_better("speedup")


def _supported_hyp(lab, **result):
    p = hypothesis.new(lab, "mathematical-discovery", "Tek sayılı elek daha hızlı")
    doc = yaml.safe_load(p.read_text())
    for k in ("problem", "current_method", "proposed_method", "rationale", "expected_advantage",
              "success_criterion", "experiment_method"):
        doc[k] = "dolu"
    doc["failure_modes"] = ["gürültü"]
    doc["algorithm"] = {"definition": "tanım", "pseudocode": "kod", "prototype": "sieve_compare"}
    doc.update(status="supported", evidence_class="B", novelty="new",
               result={"experiment": "sieve_compare", "metric": "speedup", "threshold": 1.5, "direction": ">=",
                       **result})
    p.write_text(yaml.safe_dump(doc, allow_unicode=True))
    return p


def test_discovery_requires_repeats(lab):
    _supported_hyp(lab)
    _hist(lab, "sieve_compare", [2.0, 2.1])
    (r,) = discoveries.check(lab)
    assert not r["ok"] and any("yetersiz tekrar" in x for x in r["reasons"])
    assert not list((lab.root / "research" / "discoveries").glob("*.md"))


def test_discovery_requires_stability_and_threshold(lab):
    _supported_hyp(lab, threshold=5.0)
    _hist(lab, "sieve_compare", [1.0, 2.0, 3.0])
    (r,) = discoveries.check(lab)
    assert any("kararsız" in x for x in r["reasons"]) and any("eşik geçilmedi" in x for x in r["reasons"])


def test_discovery_written_when_all_criteria_pass(lab):
    _supported_hyp(lab)
    _hist(lab, "sieve_compare", [2.0, 2.05, 1.98])
    (r,) = discoveries.check(lab)
    assert r["ok"] and r["written"].startswith("research/discoveries/H-mathematical-discovery-001")
    md = (lab.root / r["written"]).read_text()
    assert "n=3" in md and "github-actions" in md and "kanıt sınıfı **B**" in md
    assert discoveries.check(lab, write=False)[0]["ok"]


@pytest.mark.parametrize("change, msg", [
    ({"evidence_class": "D"}, "A, B veya C"),
    ({"novelty": "known"}, "keşif sayılmaz"),
    ({"result": {"experiment": "rm_rf", "metric": "x", "threshold": 1, "direction": ">="}}, "izinli deney değil"),
    ({"result": {"experiment": "sieve_compare", "metric": "x", "threshold": "çok", "direction": ">="}}, "threshold"),
])
def test_discovery_rejects_bad_docs(lab, change, msg):
    p = _supported_hyp(lab)
    doc = yaml.safe_load(p.read_text())
    doc.update(change)
    p.write_text(yaml.safe_dump(doc, allow_unicode=True))
    (r,) = discoveries.check(lab)
    assert not r["ok"] and any(msg in x for x in r["reasons"])


def test_report_and_cli(lab_root, capsys):
    lab = load(lab_root)
    _hist(lab, "sieve_compare", [2.0, 2.05, 1.98])
    md = report.render(lab, report.collect(lab, "2026-W48"))
    assert "## Tekrarlı ölçüm istatistiği" in md and "| sieve_compare | github-actions | speedup |" in md
    assert "kararlı" in md and "## Doğrulanmış keşifler" in md and "Henüz yok" in md
    assert cli.main(["--root", str(lab_root), "stats", "sieve_compare"]) == 0
    assert "n=3" in capsys.readouterr().out
    assert cli.main(["--root", str(lab_root), "stats", "yok"]) == 2
    assert cli.main(["--root", str(lab_root), "discoveries", "--dry-run"]) == 0
    assert "Keşif uydurulmaz" in capsys.readouterr().out


def test_until_target_cli(lab_root, capsys, monkeypatch):
    monkeypatch.delenv("GITHUB_ACTIONS", raising=False)
    edit_config(lab_root, lambda c: c["experiments"]["allowed"]["sieve_compare"].update(
        default_params={"limit": 1000, "repeats": 1}))
    assert cli.main(["--root", str(lab_root), "experiment", "run", "sieve_compare", "--until-target"]) == 0
    out = capsys.readouterr().out
    assert out.count("[ok]") == 3
    assert cli.main(["--root", str(lab_root), "experiment", "run", "sieve_compare", "--until-target"]) == 0
    assert capsys.readouterr().out.count("[atlandı]") == 3


def test_repeat_target_validation(lab_root):
    from lab.config import ConfigError
    edit_config(lab_root, lambda c: c["experiments"].update(repeat_target=0))
    with pytest.raises(ConfigError, match="repeat_target"):
        load(lab_root)
