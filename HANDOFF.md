# HANDOFF — SAVRAN Autonomous Discovery Lab

Her oturum işe başlamadan bunu okur, iş bitince günceller.

## Sahibin hedefi
`docs/GOREV.md` dosyasındaki tam görev metni (sahibin yazdığı). Kısaca: dört SAVRAN projesine hizmet eden,
güvenli en yüksek otonomiyle çalışan araştırma + hipotez + deney laboratuvarı; **bütçe sıfır**; Android'den yönetilecek.

## 2026-11-30 — v0.1 çekirdek (Claude, claude.ai oturumu)
Yerelde gerçekten çalıştırıldı (kanıt: `research/` altındaki kayıtlar):

| Parça | Dosya | Durum |
|---|---|---|
| Proje tanımları (4 proje) | `projects/*.yaml`, `lab/config.py` | çalışıyor, doğrulama var |
| Bütçe/güvenlik ayarı | `config/lab.yaml` | `paid_apis_allowed: true` görülürse yükleme durur |
| Kaynaklar: arXiv, Crossref, GitHub | `lab/sources/` | canlı denendi: 8 istek, 157 kayıt |
| Tekrar ayıklama | `lab/records.py` (DOI / arXiv id / repo URL / başlık özeti), `research/index.json` | ikinci taramada 50/50 tekrar yakalandı |
| Projeye sınıflandırma | `lab/classify.py` (anahtar kelime puanı, çapraz fırsat) | çalışıyor |
| Hipotez şeması | `lab/hypothesis.py` | yazıldı, **testi yok** |
| Deney motoru | `lab/experiments/runner.py` | 3 deney çalıştı; izinsiz deney reddedildi |
| Onaylı deneyler | `sieve_compare`, `sha256d_software`, `collatz_records` | 3'ü de doğruluk kontrolünden geçti |

Gerçek başarısızlık kaydı: `research/failed-attempts/EXP-20261130-171022-collatz_records.md`
(doğruluk kontrolündeki hata bulundu, düzeltildi, analiz yazıldı).

Deney izolasyonu: ayrı süreç, `python -I`, temiz ortam, CPU/bellek/dosya sınırı, süre aşımı, deney içinde ağ ve
alt süreç kapalı. Bu **yumuşak bir kum havuzu**, işletim sistemi seviyesinde izolasyon değil. Bu yüzden yalnız repodaki onaylı modüller çalışır.

## Sıradaki işler (sırayla)
1. `lab/cli.py`: `python -m lab scan | report | experiment run <ad> [--param k=v] [--force] | experiments | hypothesis new|validate|inputs | projects`
2. `lab/report.py`: haftalık rapor → `reports/weekly/YYYY-Www.md` (son 7 günün yeni kayıtları (proje başına en iyi 10),
   deneyler ve karşılaştırmaları, başarısızlıklar, hipotez durumu, tarama hataları, istek/dakika kullanımı)
3. `tests/` (pytest, ağsız; kaynak çıktıları için örnek XML/JSON fixture): config doğrulama, ayrıştırıcılar, tekrar ayıklama,
   sınıflandırma, hipotez doğrulama, deney izin listesi, süre aşımı, bellek sınırı, ağ engeli, rapor.
4. `scripts/security_check.py` (CI'da çalışır): gizli anahtar desenleri; her workflow'da `timeout-minutes`,
   en az izin (`permissions`), `pull_request_target` yok, yalnız `ubuntu-latest`; `paid_apis_allowed: false`;
   bot commit'lerinin yalnız `research/` ve `reports/` altını değiştirmesi.
5. `.github/workflows/`: `ci.yml` (push + workflow_dispatch, test + güvenlik), `daily-research.yml` (zamanlı + dispatch),
   `weekly-report.yml`, `experiment-runner.yml` (yalnız dispatch'te seçmeli liste + haftalık programda `scheduled` listesi).
   Hepsinde: `timeout-minutes` ≤ 10, `concurrency`, hata olursa günlük dosyaya yazılsın, otomasyon commit'i yalnız veri dosyalarını değiştirsin.
6. `docs/KURULUM.md`, `docs/ANDROID.md` (GitHub Mobile ile: kayıt okuma, Actions durumu, deney başlatma, PR onayı), `docs/LIMITLER.md`.
7. Sonra: Lean 4 (`formal/`, matematik hipotezleri için), Rust (yalnız ölçülmüş darboğazda).
