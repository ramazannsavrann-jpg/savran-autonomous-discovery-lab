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

## 2026-11-30 — Araştırma motoru genişletmesi, ilk hipotez, ilk formal ispat (PR #4–#9)

| PR | İş | GitHub'da gerçek sonuç |
|---|---|---|
| #4 | Kaynaklar: OpenAlex (atıflı), Zenodo, Hugging Face, resmî RSS/Atom (RISC-V, NIST, RFC, HF/OpenAI/DeepMind/Google Research, MIT, Quanta) | tam tarama 60 istek, 1280 kayıt, 401 yeni, 156 ilgisiz akış girdisi elendi, 0 hata |
| #5 | Rakip/alternatif takibi: 20 teknoloji (GitHub + HF), günlük ölçüm, haftalık karşılaştırma | 36 istek, 0 hata; arşivlenmişler (AutoGen, Lava, cgminer) yakalandı |
| #6 | Algoritma fırsatı: nicel iddia çıkarımı (×, %, times), karmaşıklık, yenilik, açık kod, atıf → açıklanabilir puan; `research/proposals/` deney önerileri | gerçek veride 37 fırsat, 12 öneri (sınıf E) |
| #7 | Tekrarlı ölçüm istatistiği (n, sd, CV, gerileme), keşif kapısı; tekrar engeli artık ortam başına 3 ölçümden sonra | Actions n=3: midstate 1,119 ± 0,068 (CV %6,1) kararlı; elek 2,13 ± 0,22 (CV %10,1) kararsız |
| #8 | **H-virtual-chip-001** + `sha256d_rounds` deneyi | tur/nonce 192 → 128 → 125 → 122,002 (−%36,46; midstate'e göre −%4,69), CV %0; saf Python süre kazancı gösterilemedi (1,04 ± 0,10) |
| (veri) | `sha256d_rounds` Actions n=3 (çalışma 46495023103) | pre3+erken red / midstate **1,068 ± 0,004 (CV %0,4)**, naive'e göre 1,606 ± 0,010 — yerelde gürültülü olan süre kazancı Actions'ta kararlı |
| #9 | **Lean 4**: `formal/SHA256EarlyReject.lean` — h64 = e61, erken red hiçbir geçerli nonce'u atmaz; `formal` workflow | Lean 4.36.0 Actions'ta derledi; negatif deneme (yanlış teorem) reddedildi |

İlkeler bu turda eklendi:
- Keşif kapısı `novelty: new` ister: bilinen tekniğin yeniden üretimi (H-virtual-chip-001) keşif değil, doğrulanmış referanstır.
- Başarısız/adil olmayan ölçüm kaydı: `research/failed-attempts/ANALIZ-20261130-sha256d_rounds-v1.md`.
- Semantic Scholar (429), NIST CSRC yayın akışı (404) denendi, eklenmedi. Bu ortamdan GitHub ve Lean indirmesi 403:
  GitHub verisi istek dalıyla, Lean denetimi Actions'ta yapılır.

## 2026-12-01 — Dış değerlendirme (ChatGPT, Perplexity) ve yön

Doğrulanıp düzeltilenler: README güncel değildi; LIMITLER'de tarama sınırı 40 yazıyordu (doğrusu 80);
`sha256d_rounds` yalnız H7 = 0 ön koşulunu sayıyordu → tam 256 bit hedef kontrolü eklendi (`full_target_hits`);
Lean ispatı "dar kapsamlı lemma" olarak etiketlendi. Doğru olmayanlar: "169 test doğrulanamadı" (main CI günlüğü:
169 passed); "1,068× naive'e göre" (midstate'e göre; naive'e göre 1,606×).
**Sahibin yönü:** laboratuvar çipe değil, genel keşfe odaklanır — yeni hipotez üretmek, yapılmamışı denemek.
Strateji: `docs/KESIF.md` (5 keşif mekanizması). Madde 0 (kritik yol teşhisi) `savran-virtual-chip` reposunun
OpenSTA/PNR akışında yapılır; bu laboratuvarın deney motoru o araçları çalıştırmaz.

## 2026-12-01 — Genel keşif motoru (sahibin yönü: çip değil, yeni hipotez üretimi)

- `lab/lbd.py`: literatür tabanlı keşif; 5 yöntemin geriye dönük testi. İki bağımsız derlemde melez yöntem önde
  (bağımsız: 0,153 vs popülerlik 0,110, p ≈ 0,11). **Olumsuz sonuç:** örneklemde yeni görünen 40/40 çift dünyada
  biliniyordu → `research/failed-attempts/ANALIZ-20261201-lbd-yerel-derlem.md`.
- `lab/gaps.py`: küresel boşluk madenciliği (OpenAlex `group_by`, ~$0,0001/istek). İlk çalıştırma 4 alan / 169 istek:
  Li-S ↔ asimetrik süperkapasitör ×102 (öngörülen 614, gözlenen 5) → **H-future-technologies-001** (taslak, E).
  Yapaylık uyarısı (kardeş kavram / özel isim) otomatik.
- Haftalık: `weekly-report` artık `gaps` (18 alanlı tohum rotasyonu, 3/hafta), `lbd fetch`, `lbd backtest` çalıştırır;
  raporda "Keşif üretimi" bölümü. Strateji ve ölçütler: `docs/KESIF.md`.
- OpenAlex kullanım bazlı fiyatlandırmaya geçti; anahtarsız → ücret mümkün değil (LIMITLER.md).

## 2026-12-01 — Mekanizma 2 (sayısal varsayım) ve OpenAlex anahtarı

- `conjecture_search` izinli deney (mathematical-discovery): 52.752 kesir / ~6 sn; 8 formül ≥ 70 basamak; hepsi büyük
  olasılıkla bilinen (π, ln 2, ln 3 klasik; Catalan 3n²+3n+1 / −2n⁴ → 1/(2G), Ramanujan Machine 2021 ailesi). Mekanizma
  doğrulandı, yeni varsayım yok. Periyodik kesir → ikinci derece irrasyonel (Euler/Lagrange) ve (c·a, c²·b) eşdeğerleri
  otomatik elenir. Raporda "Sayısal varsayımlar" bölümü.
- OpenAlex: isteğe bağlı ücretsiz anahtar (`OPENALEX_API_KEY` secret) desteği; sahibe kurulum adımları KURULUM §6.

## 2026-12-01 — OpenAlex anahtarı, kalıcı depo, boşlukların metin kontrolü

- OpenAlex anahtarı (sahip ekledi) Actions'ta doğrulandı: günlük bütçe $1, kredi 10.000. `openalex-status` anahtarı yazdırmaz.
- `research/store/`: OpenAlex yanıtları gzip, 90 gün yeniden istenmez (yeniden çalıştırmada 368 isabet / 18 yeni istek).
- http: 429/5xx/zaman aşımında yeniden deneme (ilk anahtarlı taramada arXiv 429 ile 12 sorgu kaybolmuştu).
- **H-future-technologies-001 çürütüldü:** ×102 boşluk etiketleme yapaylığıydı (metin düzeyinde kardeşlerle aynı oran,
  p ≈ 0,05–0,09). `gaps.text_check`: kardeş tabanı + Poisson. Analiz: `research/failed-attempts/ANALIZ-20261201-gaps-*`.
  Yeni çalıştırma (6 alan): 5 "kardeşlerine göre anlamlı az çalışılmış" aday; en makulü perovskit ↔ organik PV kavramları.

## Sıradaki işler (sırayla)
**A. (Sahibin isteği, 2026-12-01) Mobil kontrol paneli:** sahip telefondan laboratuvarın ne üzerinde çalıştığını,
araştırmaları, hipotezleri, boşlukları, varsayımları, deneyleri, workflow durumunu ve haftalık raporu görebilmeli.
Sıfır bütçe: GitHub Pages üzerinde statik PWA (ana ekrana eklenebilir); veri `research/` + `reports/` JSON/MD'den,
Actions'ın ürettiği `dashboard.json` ile (kod `site/` altında, veri commit'i yine bot). Önce B ve C'deki işleri bitir.
**B.** Formül avını taranmamış uzaylara genişlet (ζ(5), Γ(1/4), karma sabitler; b(n) = s·nᵏ·(n+t)ᵐ) + literatür kontrolü.
**C.** `gaps` geriye dönük test: 2018'e kadarki veriyle boşluk bul, sonra kapanıp kapanmadığını ölç.
0. **Önce (sahibin onayı, 30 Kasım 23:22):** Virtual Chip tam çip kritik yol teşhisi. Kaynak: ai-saasavran
   `tartisma` dalı, `tartisma/sonuc/2026-11-28-1048-sha-256d-madenci-pipeline-inda-intel-tur.md` (Gemini hakem kararı).
   Soru: DA=1/DA=3 tur düzleştirmesi 4 aşamalı dilimde gecikmeyi −%22–24 düşürüyor ama tam madencide alan başına hız
   yalnız +%0–5 (SYNTH:sky130). Tam çipte frekansı sınırlayan yol SHA turu mu, yoksa giriş/orta aşama, mesaj çizelgesi
   (W) fan-out'u ya da kablolama mı? (sınıf E — test edilmedi)
   - Adım 1: taban tasarımda OpenSTA ile en kötü 20 yolun başlangıç/bitiş register'ları ve net/hücre gecikme oranı.
   - Adım 2: yalnız bundan sonra DA=3 ve DA=1 aynı PNR ayarları ve birden fazla tohumla (ortanca + aralık).
   - Kabul eşiği (değişmedi): PNR fmax ≥ +%8, alan başına hız ≥ +%5, döngü başına enerji ≤ +%5.
   - US10755242 "ertelenmiş A" metni doğrulanamadı (sınıf D); patent metni istek dalıyla alınırsa kontrol et.
1. **Keşif motoru:** (a) ✓ yapıldı (çürütüldü). (b) `gaps` için geriye dönük test: `publication_year` sınırlı `group_by` ile
   2018'e kadar boşluk say, sonra kapanıp kapanmadığını ölç (yöntemin keşif gücü). (c) Mekanizma 2'yi Ramanujan Machine'in taramadığı uzaylara genişlet (ζ(5), Γ(1/4), karma sabitler; b(n) = s·nᵏ·(n+t)ᵐ) ve bulunanları literatürde kontrol et (istek dalı).
2. Önerilerden (research/proposals/) gerçekten ölçülebilir olanı seç: yeni deney modülü (PR) → ilk `novelty: new` adayı.
   Aday yön (sınıf D): H-virtual-chip-002 — tur + takvim kelimesi başına iş birimi modeliyle Virtual Chip enerji tahmini.
3. Pay (share) hedefi için erken red: `H7 < T` koşulunda 61. turda karar (elde/taşma analizi) — önce Lean'de ifade et.
4. Mathematical Discovery için ilk hipotez (ör. Collatz rekor aramasında önbellek/budama) + Lean'de küçük bir lemma.
5. Zamanlı tetiklerin kendiliğinden çalıştığını doğrula (yarın 04:17 UTC daily-research); 60 gün kuralı için aylık kontrol.
6. Rust: yalnız ölçülmüş darboğazda (ör. saf Python SHA-256 → Rust ile tur başına süre), sınıf B karşılaştırma.
