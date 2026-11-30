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

## 2026-11-30 — İlk gerçek GitHub Actions çalışmaları (PR #1 birleşti)

Workflow'lar `main`'de API ile elle tetiklendi; üçü de **başarılı**. Bot commit'leri yalnız `research/` ve `reports/` değiştirdi.

| Workflow | Çalışma | Süre | Sonuç | Bot commit |
|---|---|---|---|---|
| ci (main) | 46481319449 | ~15 sn | success | — |
| experiment-runner (`scheduled`, `force`) | 46481415657 | 11 sn | sieve_compare ok, sha256d_software ok (github-actions, 4 çekirdek) | `fd01451` |
| daily-research | 46481583154 | ~1 dk 47 sn | 29 istek · 631 kayıt · 445 yeni · 186 tekrar · 0 hata | `21ca9e0` |
| weekly-report (`week=2026-W49`) | 46481968320 | — | `reports/weekly/2026-W49.md` | `81e6f4e` |

İlk Actions ölçümleri (sınıf B, github-actions, 4 çekirdek; tek ölçüm): sieve en iyi/klasik 2,36× (odd_only);
SHA-256d midstate hızlanması 1,074× (SW). Aynı deney yerelde 1,02× ve 1,29× vermişti ⇒ tek ölçüm gürültülü
(madde 3'ün gerekçesi).

Notlar:
- PR #1 squash yerine merge commit ile birleşti; ilk sıfırdan denemenin commit'leri geçmişte var, dosyaları ağaçta yok.
- Sahibin diğer oturumu `c399332` ile CLAUDE.md'ye kalıcı birleştirme onayı ve `.claude/settings.json` izin listesi ekledi.
- Rapordaki aylık dakika tahmini yanlıştı (tek günlük veriyi haftalık sayıyordu); artık veri olan gün sayısına göre
  hesaplanıyor ve 7 günden az veride "kaba tahmin" uyarısı veriyor.

## Birleştirme yetkisi

2026-11-30: sahip `.claude/settings.json`'a `gh api -X PUT …/pulls/*` iznini ekledi; PR #2 Claude tarafından squash ile
birleştirildi (`6d5356e`). CLAUDE.md kuralı: testler + `security_check.py` geçince Claude birleştirir.

## 2026-11-30 — İstek dalı yöntemi (CLAUDE.md'deki "istek dalı yöntemi")

`lab/istek.py`, `python -m lab istek-yeni|istek-isle`, `.github/workflows/istek.yml`, belgeler: KURULUM §5.
`istek/<ad>` dalına itilen `research/istek/<id>/istek.yaml` → Actions indirir → sonuç aynı dala commit'lenir.
Güvenlik: yalnız https GET, özel/yerel IP engeli (yönlendirmelerde de), boyut/sayı sınırı, dal kapsamı denetimi
(main'e göre yalnız `research/istek/`), içerik çalıştırılmaz. CI artık `istek/**` dallarında çalışmaz.
Testler: 17 yeni ağsız test (toplam 117).
Doğrulama:
- GitHub'da **red yolu** denendi: `istek/kapsam-denemesi` dalı birleşmemiş kod içerdiği için kapsam denetimi
  reddetti (çalışma 46482884694), bot commit atmadı. Bu sırada bulunan kusur (red durumunda da commit adımının
  çalışması) düzeltildi.
- İndirme kodu bu ortamın gerçek ağıyla denendi: python.org 200 (52 KB), arXiv 200. Yönlendirme ile özel IP
  denemesi burada vekil sunucuda 403 aldığı için sonuç vermedi; yönlendirme koruması birim testleriyle doğrulandı.
- **GitHub'da başarılı yol doğrulandı** (PR #2 birleştikten sonra, çalışma 46485369051, dal `istek/ilk-deneme`):
  python.org 200 (52 KB), arXiv 200, `https://localhost/` → "özel/yerel adrese izin yok" (reddedildi).
  Sonuç bot commit'i `609615b` ile dala yazıldı. Bir URL reddedildiği için iş bilinçli olarak "failure" gösterir.
- Test dalları `istek/kapsam-denemesi` ve `istek/ilk-deneme` örnek olarak duruyor; silinebilir.

## Sıradaki işler (sırayla)
1. İlk gerçek hipotez: `python -m lab hypothesis inputs virtual-chip` → taslak → alanları doldur → `proposed`.
   Aday (sınıf E): SHA-256d'de midstate + erken red; ölçülen midstate hızlanması 1,02–1,29× (SW, gürültülü).
2. Haftalık raporda deney tekrarlarından ortalama/sapma ve gerileme uyarısı (tek ölçüm gürültülü — yukarıdaki kanıt).
3. Zamanlı tetiklerin ilk kez kendiliğinden çalıştığını doğrula (daily-research 04:17 UTC, experiment-runner çarşamba,
   weekly-report pazartesi); 60 gün etkinlik kuralına karşı aylık kontrol (LIMITLER.md).
4. Lean 4 (`formal/`, matematik hipotezleri için), Rust (yalnız ölçülmüş darboğazda).
