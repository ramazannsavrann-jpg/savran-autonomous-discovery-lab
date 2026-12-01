from lab import cli, prizes

YAML = """
- number: "1"
  prize: "$500"
  status: {state: "disproved (Lean)"}
  tags: ["number theory"]
- number: "64"
  prize: "$1000"
  status: {state: "falsifiable"}
  tags: ["graph theory", "cycles"]
  oeis: ["N/A"]
  forum: {posts: 3}
- number: "30"
  prize: "$1000"
  status: {state: "open"}
  tags: ["sidon sets"]
  oeis: ["A143824"]
- number: "9"
  prize: "no"
  status: {state: "verifiable"}
"""


def test_catalog_selects_open_prized_and_scores():
    cat = prizes.catalog(prizes.load_yaml(YAML))
    assert cat["totals"] == {"problems": 4, "prized": 3, "open_prized": 2, "open_prize_usd": 2000,
                             "computational_unprized": 1}
    nums = [r["number"] for r in cat["problems"]]
    assert nums == ["64", "30"]                     # karşı örnekle çürütülebilir olan önce
    assert cat["problems"][0]["assessment"]["class"] == "F" and cat["problems"][1]["oeis"] == ["A143824"]


def test_amount_parsing():
    assert prizes._amount("$1,000") == 1000 and prizes._amount("no") == 0 and prizes._amount(None) == 0


def test_cli_prizes_from_file(lab_root, tmp_path, capsys):
    f = tmp_path / "p.yaml"
    f.write_text(YAML)
    assert cli.main(["--root", str(lab_root), "prizes", "--file", str(f)]) == 0
    assert (lab_root / "research" / "prizes" / "erdos-catalog.json").exists()
    assert "açık ödüllü 2" in capsys.readouterr().out
