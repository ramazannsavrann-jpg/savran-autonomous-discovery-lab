# Kurulum

Bütçe: **0 USD**. Ücretli API, Claude API veya ücretli sunucu kullanılmaz. Her şey
GitHub Actions'ın ücretsiz standart `ubuntu-latest` runner'larında ya da kendi bilgisayarınızda çalışır.

## 1. Yerel kurulum (bilgisayar)

Gereksinim: Python ≥ 3.10, git.

```bash
git clone https://github.com/ramazannsavrann-jpg/savran-autonomous-discovery-lab.git
cd savran-autonomous-discovery-lab
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
```

Doğrulama:

```bash
python scripts/security_check.py      # kural/güvenlik denetimi → "✓ Güvenlik denetimi temiz."
python -m lab validate                # yapılandırma
python -m pytest -q                   # ağsız testler
```

## 2. CLI kullanımı

| Komut | Ne yapar |
|---|---|
| `python -m lab validate` | `config/lab.yaml` doğrular |
| `python -m lab status` | Günlük (journal) özeti |
| `python -m lab research [--dry-run]` | arXiv taraması (`--dry-run`: istek atmaz) |
| `python -m lab experiment list` | İzinli deneyler |
| `python -m lab experiment run <id\|all> [--timeout N] [--json]` | İzinli deneyi çalıştırır; `--timeout` yalnız **kısaltır** |
| `python -m lab report weekly [--week 2026-W48 \| --previous]` | Haftalık rapor |

Veri klasörü sırası: `--data-dir` > `LAB_DATA_DIR` ortam değişkeni > `./data` (git'e girmez).

Çıkış kodları: `0` başarılı, `1` deney/tarama başarısız, `2` reddedildi ya da geçersiz girdi/yapılandırma.

## 3. GitHub Actions kurulumu

1. PR `main`'e birleştirildikten sonra **Settings → Actions → General**:
   - *Actions permissions*: "Allow all actions" (ya da en azından `actions/checkout`, `actions/setup-python`).
   - *Workflow permissions*: varsayılan "Read" kalabilir; veri yazan workflow'lar `permissions: contents: write`
     ile kendi yetkisini açıkça ister. Kuruluş ayarı buna izin vermiyorsa "Read and write" seçin.
2. Zamanlanmış (`schedule`) workflow'lar **yalnızca varsayılan dalda (main)** çalışır; PR birleşmeden tetiklenmez.
3. İlk denemeyi elle yapın: **Actions → experiment-runner → Run workflow**. İlk çalıştırma
   `lab-data` dalını otomatik oluşturur.

| Workflow | Tetik | Ne yapar | Yazdığı yer |
|---|---|---|---|
| `ci` | push (main), PR, elle | security_check + validate + pytest | — (yalnız okur) |
| `daily-research` | her gün 04:17 UTC, elle | arXiv taraması | `lab-data` dalı |
| `weekly-report` | pazartesi 05:41 UTC, elle (hafta seçilebilir) | önceki ISO haftanın raporu | `lab-data` dalı |
| `experiment-runner` | çarşamba 03:29 UTC, elle (deney seçilir) | izinli deneyler | `lab-data` dalı |

Tüm workflow'lar: `runs-on: ubuntu-latest`, `timeout-minutes: 10`, `concurrency` tanımlı.
Veri yazan üçü aynı `lab-data-writer` grubunu paylaşır, böylece aynı anda iki push çakışmaz.

## 4. Veri düzeni (`lab-data` dalı)

```
journal.jsonl                     # her çalışma (ok/failed/timeout/rejected) — yalnız ekleme
research/YYYY-MM-DD.{json,md}     # günlük literatür + seen.json (tekrar önleme)
experiments/<id>/<zaman>.json     # deney sonucu + ortam bilgisi
reports/weekly/YYYY-Www.md        # haftalık rapor
```

Kod `main`'de, üretilen veri `lab-data`'da tutulur: bot `main`'e asla commit atmaz.

## 5. Yeni deney eklemek

1. `lab/experiments.py` içinde `def deneyim(params) -> dict` yazın; parametre sınırlarını `_int_param` ile denetleyin.
2. `REGISTRY` sözlüğüne ekleyin.
3. `config/lab.yaml` → `experiments.allowlist` altına `timeout_seconds` (≤ 300) ve `params` ile ekleyin
   (tüm sürelerin toplamı ≤ 480 sn).
4. `.github/workflows/experiment-runner.yml` seçeneklerine aynı kimliği ekleyin
   (`security_check.py` uyumsuzluğu yakalar).
5. `tests/` altına ağsız test yazın, `python -m pytest -q` ve `python scripts/security_check.py` çalıştırın.
