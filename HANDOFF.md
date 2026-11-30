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

## 2026-11-30 — v0.2: HANDOFF 1–6 tamamlandı (Claude Code, dal `claude/savran-discovery-lab-tasks-m302sa`)

v0.1 kodu yeniden yazılmadı; üzerine eklendi. Doğrulama: `python scripts/security_check.py` temiz,
`python -m pytest -q` → **100 passed** (ağsız), actionlint 1.7.12 → 4 workflow temiz.

| # | İş | Dosya | Kanıt |
|---|---|---|---|
| 1 | CLI | `lab/cli.py` | HANDOFF'taki tüm komutlar + `scan --skip-if-done`, `experiment run --scheduled`, `log-run`; `tests/test_cli.py` |
| 2 | Haftalık rapor | `lab/report.py` | kayıtlar (proje başına en iyi 10), deney + karşılaştırma, başarısızlıklar, hipotezler, tarama hataları, istek ve Actions dakikası; `tests/test_report.py` |
| 3 | Ağsız testler | `tests/` (+ `fixtures/` arXiv XML, Crossref/GitHub JSON) | 100 test; soket engeli `conftest.py`, engelin çalıştığı ayrıca test ediliyor |
| 4 | Güvenlik denetimi | `scripts/security_check.py` | 30 test, ihlaller kasıtlı enjekte edilerek; ek: deney modüllerinde ağ/alt süreç importu yasağı, ücretli SDK/bağımlılık taraması |
| 5 | Workflow'lar | `.github/workflows/{ci,daily-research,weekly-report,experiment-runner}.yml`, `scripts/commit_data.sh` | bot commit yalnız `research/`+`reports/` (betik + `--bot-diff`, yerel bare repo ile 4 test); her çalışma `research/actions-log.jsonl`'a |
| 6 | Belgeler | `docs/KURULUM.md`, `docs/ANDROID.md`, `docs/LIMITLER.md` | — |

Uçtan uca (yerel, gerçek ağ): `scan --project mathematical-discovery` → 7 istek, 127 kayıt, 124 yeni, 0 hata, 21 sn;
ardından rapor bu verilerle üretildi. (Bu tarama geçici kopyada yapıldı, repoya veri eklenmedi.)

### v0.1 kodunda bulunan ve düzeltilen hatalar
1. **Deney kaydı üzerine yazma:** aynı saniyede iki çalıştırma aynı `EXP-…` kimliğini alıyor, ilk JSON kaydı
   siliniyordu. Artık `-2`, `-3` eki alıyor (`runner.run`). Test: `test_duplicate_run_skipped_unless_forced`.
2. **Yanıltıcı karşılaştırma:** deney, parametreleri farklı önceki çalıştırmayla kıyaslanıyordu ("asal sayısı −%47").
   Artık önce aynı parametreli son başarılı çalıştırma seçiliyor; farklıysa CLI ve rapor bunu açıkça yazıyor.
3. **Tekrar ayıklama — başlık normalleştirme:** `—`, `’` gibi ASCII dışı noktalama kelimeleri birleştiriyordu
   (`Hızlı—Algoritma` → `hzlalgoritma`), `ı` düşüyordu. Düzeltildi. Mevcut 191 kayıttan yalnız 2'sinin başlık
   anahtarı değişiyor ve ikisinin de DOI anahtarı var; tekrar ayıklama bozulmaz.

### Doğrulanmamış olanlar (dürüstlük notu)
- Workflow'lar **GitHub'da hiç çalışmadı** (PR birleşmeden `schedule` çalışmaz). İlk iş: sıradaki işler 1.
- `GITHUB_TOKEN` ile `main`'e push, repo/kuruluş "Workflow permissions" ayarına ve dal korumasına bağlı (KURULUM §1).
- `docs/ANDROID.md` adımları telefonda denenmedi.
- Programlı deneyler yerelde zaten ölçüldüğü için Actions'ta tekrar-önleme yüzünden **atlanacak**; Actions
  ölçümü için ilk seferde `force` seçilmeli (bilinçli tasarım; LIMITLER.md).

## Sıradaki işler (sırayla)
1. PR birleşince Actions'tan elle: `experiment-runner` (`scheduled`, `force` işaretli) → `daily-research` →
   `weekly-report`. `main`'de veri commit'lerini ve `research/actions-log.jsonl`'u doğrula; sonucu buraya yaz.
2. İlk gerçek hipotez: `python -m lab hypothesis inputs virtual-chip` → taslak → alanları doldur → `proposed`.
   Aday (sınıf E): SHA-256d'de midstate + erken red; mevcut ölçüm midstate hızlanması yalnız ~1,02–1,09× (SW).
3. Haftalık raporda deney tekrarlarından ortalama/sapma ve gerileme uyarısı (tek ölçüm gürültülü).
4. 60 gün etkinlik kuralına karşı aylık kontrol (LIMITLER.md).
5. Lean 4 (`formal/`, matematik hipotezleri için), Rust (yalnız ölçülmüş darboğazda).
