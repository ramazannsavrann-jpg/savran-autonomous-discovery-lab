from fractions import Fraction

import pytest

from lab import pcf_literature as pl

TEXT = """some prose
[()->zeta(3),[0,(2*n-1)*(17*n^2-17*n+5)],[6,-n^6]]
[()->Pi,[0,1],
[4,n^2]]
[(a,b,z)->F11(a,b,z),[1,b-z],[z,(n+b-1)*n*z]]
[()->2^(1/3),[[0,1],[2,3]],[[1,2],[3,4]]]
[()->bad,[0,sin(n)],[1,n]]
"""


def test_parse_poly_and_shift():
    assert pl.parse_poly("(2*n-1)*(n^2-n+1)") == [-1, 3, -3, 2]
    assert pl.parse_poly("-n^6")[-1] == -1
    assert pl.parse_poly("n/2+1") == [1, Fraction(1, 2)]
    assert pl.parse_poly("z*n", {"z": "1/2"}) == [0, Fraction(1, 2)]
    assert pl.shift([0, 0, 1], 1) == [1, 2, 1]
    with pytest.raises(ValueError):
        pl.parse_poly("__import__('os')")


def test_build_index_and_lookup():
    idx = pl.build_index(TEXT)
    assert [e["value"] for e in idx["entries"]] == ["zeta(3)", "Pi", "(a,b,z)->F11(a,b,z)"]
    assert idx["skipped"] == 2  # periyot 2 ve sin(n)
    apery = pl.lookup(idx, (5, 27, 51, 34), (0,) * 6 + (-1,))
    assert apery and apery[0]["value"] == "zeta(3)" and apery[0]["shift"] == 0
    a1 = [int(x) for x in pl.shift([5, 27, 51, 34], 2)]
    b1 = [int(x) for x in pl.shift([0] * 6 + [-1], 2)]
    assert any(h["shift"] == -2 for h in pl.lookup(idx, a1, b1))  # Apéry kuyruğu iki adım kaydırılmış
    assert pl.lookup(idx, (7, 1), (0, 0, 9)) == []


def test_annotate_marks_known_and_unknown(tmp_path):
    import json
    (tmp_path / pl.INDEX).parent.mkdir(parents=True)
    (tmp_path / pl.INDEX).write_text(json.dumps(pl.build_index(TEXT)))
    conj = [{"a": [5, 27, 51, 34], "b": [0] * 6 + [-1]}, {"a": [7, 1], "b": [0, 0, 9]}]
    s = pl.annotate(tmp_path, conj)
    assert s["known_in_dictionary"] == 1
    assert conj[0]["literature"]["status"].startswith("bilinen")
    assert "yenilik kanıtı değil" in conj[1]["literature"]["status"]


def test_cli_conjectures_check_writes_annotation(lab_root, capsys):
    import json
    from lab import cli
    from lab.experiments import runner
    from lab.config import load
    (lab_root / pl.INDEX).parent.mkdir(parents=True)
    (lab_root / pl.INDEX).write_text(json.dumps(pl.build_index(TEXT)))
    rec = runner.run(load(lab_root), "conjecture_search",
                     {"space": "symmetric", "sym_degree": 1, "q_lead_max": 17, "q_range": 5, "b_power": 6,
                      "b_scales": "-1", "constants": "extended", "constants_only": "zeta3", "mobius_bound": 6,
                      "depth": 40, "hp_depth": 300}, force=True)
    assert rec["status"] == "ok", rec.get("error")
    assert cli.main(["--root", str(lab_root), "conjectures", "check"]) == 0
    doc = json.loads((lab_root / "research" / "conjectures" / f"{rec['id']}.json").read_text())
    assert doc["literature_check"]["known_in_dictionary"] >= 1
    assert "sözlükte" in capsys.readouterr().out


def test_cli_conjectures_rejects_unknown_profile(lab_root):
    from lab import cli
    assert cli.main(["--root", str(lab_root), "conjectures", "run", "--profile", "yok"]) == 2
