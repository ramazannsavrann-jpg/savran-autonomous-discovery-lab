import pytest

from conftest import edit_config
from lab.config import ConfigError, load


def test_real_config_loads_four_projects(lab):
    assert set(lab.projects) == {"ai-saasavran", "future-technologies", "mathematical-discovery", "virtual-chip"}
    assert lab.budget["paid_apis_allowed"] is False
    assert lab.budget["request_delay_seconds"] >= 3


@pytest.mark.parametrize("mutate, msg", [
    (lambda c: c["budget"].update(paid_apis_allowed=True), "paid_apis_allowed"),
    (lambda c: c["budget"].pop("paid_apis_allowed"), "paid_apis_allowed"),
    (lambda c: c["budget"].update(request_delay_seconds=1), "en az 3"),
    (lambda c: c["budget"].update(max_queries_per_run=0), "max_queries_per_run"),
    (lambda c: c["experiments"].update(allowed={}), "boş"),
    (lambda c: c["experiments"]["allowed"]["sieve_compare"].update(timeout_seconds=601), "timeout_seconds"),
    (lambda c: c["experiments"]["allowed"]["sieve_compare"].update(memory_mb=4096), "memory_mb"),
    (lambda c: c["experiments"]["allowed"]["sieve_compare"].update(project="yok"), "bilinmeyen proje"),
    (lambda c: c["experiments"].update(scheduled=["izinsiz"]), "izinli listede değil"),
    (lambda c: c["experiments"]["allowed"].update({"kötü-ad": {"project": "virtual-chip",
                                                             "timeout_seconds": 5, "memory_mb": 64}}), "geçersiz deney adı"),
])
def test_invalid_config_rejected(lab_root, mutate, msg):
    edit_config(lab_root, mutate)
    with pytest.raises(ConfigError, match=msg):
        load(lab_root)


def test_project_file_name_must_match_id(lab_root):
    (lab_root / "projects" / "virtual-chip.yaml").rename(lab_root / "projects" / "vc.yaml")
    with pytest.raises(ConfigError, match="dosya adı"):
        load(lab_root)


def test_project_missing_field(lab_root):
    p = lab_root / "projects" / "virtual-chip.yaml"
    p.write_text(p.read_text(encoding="utf-8").replace("goal:", "hedef:"), encoding="utf-8")
    with pytest.raises(ConfigError, match="'goal' eksik"):
        load(lab_root)
