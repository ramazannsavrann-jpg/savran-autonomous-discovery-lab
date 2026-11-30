from lab import cli, research


def run(capsys, *args):
    rc = cli.main(list(args))
    out = capsys.readouterr()
    return rc, out.out, out.err


def test_validate(capsys):
    rc, out, _ = run(capsys, "validate")
    assert rc == 0 and "Yapılandırma geçerli" in out


def test_experiment_list(capsys):
    rc, out, _ = run(capsys, "experiment", "list")
    assert rc == 0 and "prime_sieve" in out and "KODDA YOK" not in out


def test_experiment_run_rejected(capsys, tmp_path):
    rc, _, err = run(capsys, "--data-dir", str(tmp_path), "experiment", "run", "rm_rf")
    assert rc == 2 and "REDDEDİLDİ" in err


def test_experiment_run_ok(capsys, tmp_path, make_config):
    def small(raw):
        raw["experiments"]["allowlist"]["prime_sieve"]["params"] = {"limit": 100, "repeats": 1}
    _, p = make_config(small)
    rc, out, _ = run(capsys, "--config", str(p), "--data-dir", str(tmp_path / "d"),
                     "experiment", "run", "prime_sieve")
    assert rc == 0 and "[ok] prime_sieve" in out


def test_bad_config_exit_code(capsys, tmp_path):
    bad = tmp_path / "bad.yaml"
    bad.write_text("budget: {monthly_usd: 10}\n", encoding="utf-8")
    rc, _, err = run(capsys, "--config", str(bad), "validate")
    assert rc == 2 and "monthly_usd" in err


def test_research_cli(capsys, tmp_path, monkeypatch, sample_atom):
    monkeypatch.setattr(research, "http_fetch", lambda url: sample_atom)
    monkeypatch.setattr(research.time, "sleep", lambda s: None)
    # run_daily varsayılan argümanları tanımlanma anında bağlanır; CLI'ın çağırdığı
    # fonksiyonu sahte fetch ile sarmalıyoruz.
    orig = research.run_daily
    monkeypatch.setattr(research, "run_daily",
                        lambda cfg, d, **kw: orig(cfg, d, fetch=lambda u: sample_atom,
                                                  sleep=lambda s: None, **kw))
    rc, out, _ = run(capsys, "--data-dir", str(tmp_path), "research")
    assert rc == 0 and "2 yeni makale" in out


def test_research_cli_all_fail_returns_1(capsys, tmp_path, monkeypatch):
    orig = research.run_daily

    def boom(u):
        raise OSError("ağ yok")

    monkeypatch.setattr(research, "run_daily",
                        lambda cfg, d, **kw: orig(cfg, d, fetch=boom, sleep=lambda s: None, **kw))
    rc, _, err = run(capsys, "--data-dir", str(tmp_path), "research")
    assert rc == 1 and "BAŞARISIZ" in err


def test_research_dry_run(capsys, tmp_path):
    rc, out, _ = run(capsys, "--data-dir", str(tmp_path), "research", "--dry-run")
    assert rc == 0 and "export.arxiv.org" in out


def test_report_and_status(capsys, tmp_path):
    rc, out, _ = run(capsys, "--data-dir", str(tmp_path), "report", "weekly", "--week", "2026-W48")
    assert rc == 0 and "2026-W48.md" in out
    rc, _, err = run(capsys, "--data-dir", str(tmp_path), "report", "weekly", "--week", "x")
    assert rc == 2
    rc, out, _ = run(capsys, "--data-dir", str(tmp_path), "status")
    assert rc == 0 and "report" in out


def test_status_empty(capsys, tmp_path):
    rc, out, _ = run(capsys, "--data-dir", str(tmp_path / "bos"), "status")
    assert rc == 0 and "henüz kayıt yok" in out
