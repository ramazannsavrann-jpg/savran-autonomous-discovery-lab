# CLAUDE.md — SAVRAN Autonomous Discovery Lab

Bu repoda çalışan Claude için kalıcı kurallar. Önce `HANDOFF.md`, sonra `docs/GOREV.md` okunur.

## Değişmez kurallar

1. **Bütçe 0.** Ücretli API (Claude/Anthropic, OpenAI vb.), ücretli sunucu, larger runner eklenmez.
2. **Workflow'lar:** yalnız `runs-on: ubuntu-latest`, her job `timeout-minutes` ≤ 10, her workflow'da
   `concurrency` ve `permissions`. `pull_request_target` ve `matrix` yok. `run:` içinde
   `${{ inputs.* }}` doğrudan kullanılmaz; `env:` üzerinden geçirilir.
3. **Deneyler** yalnız `config/lab.yaml` → `experiments.allowlist` + `lab/experiments.py` `REGISTRY`
   ikisinde de varsa çalışır. experiment-runner seçenekleri izin listesiyle aynı tutulur.
4. **Testler ağsızdır** (`tests/conftest.py` soketleri engeller). Ağ gereken kod tek noktadan
   (`research.http_fetch`) geçer ve testte sahtesi verilir.
5. **Dürüstlük:** çalışmayan hiçbir şey "bitti" diye raporlanmaz; sonuçlar A–F kanıt sınıfıyla etiketlenir.
6. **Git:** `main`'e doğrudan push yok. Ayrı dal + PR; birleştirmeyi kurucu onaylar.
   Bot verisi yalnızca `lab-data` dalına yazılır.

## Her değişiklikten sonra

```bash
python scripts/security_check.py && python -m lab validate && python -m pytest -q
```

Üçü de temiz değilse iş bitmemiştir. İş bitince `HANDOFF.md` güncellenir.

## Yapı

```
config/lab.yaml          tek yetki kaynağı (bütçe, sorgular, deney izin listesi)
lab/cli.py               python -m lab ...
lab/research.py          arXiv taraması
lab/experiments.py       deney kayıt defteri + izin listesi denetimli çalıştırıcı
lab/report.py            haftalık rapor
lab/journal.py           yalnız-ekleme günlük
scripts/security_check.py  kural/güvenlik denetimi (CI'da zorunlu)
scripts/data_branch.sh     lab-data dalını hazırla/yayınla
.github/workflows/       ci, daily-research, weekly-report, experiment-runner
docs/                    GOREV, KURULUM, ANDROID, LIMITLER
```
