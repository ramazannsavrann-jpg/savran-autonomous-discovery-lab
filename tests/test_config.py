import pytest

from lab.config import ConfigError, load_config, resolve_data_dir


def test_default_config_is_valid():
    cfg = load_config()
    assert cfg.monthly_usd == 0
    assert cfg.paid_apis_allowed is False
    assert set(cfg.experiments) == {"sorting_benchmark", "monte_carlo_pi", "prime_sieve"}
    assert cfg.request_delay_seconds >= 3


@pytest.mark.parametrize("mutate, message", [
    (lambda r: r["budget"].update(monthly_usd=5), "monthly_usd"),
    (lambda r: r["budget"].update(paid_apis_allowed=True), "paid_apis_allowed"),
    (lambda r: r["research"].update(request_delay_seconds=1), "request_delay_seconds"),
    (lambda r: r["research"].update(queries=[]), "queries"),
    (lambda r: r["experiments"].update(allowlist={}), "allowlist"),
    (lambda r: r["experiments"]["allowlist"]["prime_sieve"].update(timeout_seconds=301), "timeout_seconds"),
    (lambda r: [v.update(timeout_seconds=200) for v in r["experiments"]["allowlist"].values()], "toplamı"),
])
def test_invalid_configs_rejected(make_config, mutate, message):
    with pytest.raises(ConfigError, match=message):
        make_config(mutate)


def test_missing_config_file(tmp_path):
    with pytest.raises(ConfigError, match="bulunamadı"):
        load_config(tmp_path / "yok.yaml")


def test_data_dir_resolution(monkeypatch, tmp_path):
    monkeypatch.delenv("LAB_DATA_DIR", raising=False)
    assert resolve_data_dir().name == "data"
    monkeypatch.setenv("LAB_DATA_DIR", str(tmp_path / "env"))
    assert resolve_data_dir() == (tmp_path / "env").resolve()
    assert resolve_data_dir(str(tmp_path / "cli")) == (tmp_path / "cli").resolve()
