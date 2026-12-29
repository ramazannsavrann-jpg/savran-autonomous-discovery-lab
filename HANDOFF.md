# HANDOFF — SAVRAN Autonomous Discovery Lab

Her oturum işe başlamadan bunu okur, iş bitince günceller.

## Yeni hesap / yeni oturum: buradan başla

- Repo: `ramazannsavrann-jpg/savran-autonomous-discovery-lab` (herkese açık). Yeni Claude hesabının GitHub'a bağlı
  olması ve Claude GitHub uygulamasının bu repoya erişmesi gerekir (claude.ai → GitHub bağlantısı).
- Sırlar repoda kalıcıdır, hesaba bağlı değildir: `OPENALEX_API_KEY` (Actions secret, günlük $1) tanımlı.
- Çalışma düzeni: ayrı dal → PR → testler + `scripts/security_check.py` geçince **squash** ile birleştir
  (`gh api -X PUT repos/…/pulls/<n>/merge -f merge_method=squash`; izin `.claude/settings.json`'da). Squash sonrası dalı
  `origin/main`'den yeniden başlat (aksi halde sonraki PR çakışır).
- Bu ortamdan GitHub ve bazı siteler 403 olabilir: veri gerekiyorsa **istek dalı yöntemi** (KURULUM §5).
- Mobil panel: https://ramazannsavrann-jpg.github.io/savran-autonomous-discovery-lab/
- 2026-12-03 doğrulandı: zamanlı işler kendiliğinden çalışıyor (`experiment-runner` 02:57, `daily-research` 03:50 UTC,
  ardından `pages` — hepsi başarılı).
- Önce bu dosyanın "Sıradaki işler" bölümünü, sonra `docs/KESIF.md` ve `docs/ODULLU.md`'yi oku.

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

## 2026-12-01 — HANDOFF B, C, A tamamlandı (Claude Code, dal `ccr-116527bf-cgc70i`)

**B. Formül avı genişletmesi (PR #21, birleşti).** `conjecture_search`: 32 sabit (ζ(5), Γ(1/4), Gauss G, lemniskat ϖ,
karma çarpım/oranlar), yeni uzaylar `shifted` b(n) = s·nᵏ·(c·n+t)ᵐ ve `symmetric` a(n) = (2n+1)·Q(n(n+1)); iki sabitli
karma eşleşme (LLL); eşdeğerlik indirgemesi; uzay başına zorunlu kontrol formülü (4/π, Apéry, RM ζ(5)).
**Otomatik literatür kontrolü:** `lab/pcf_literature.py` — H. Cohen, *Continued Fractions of Polynomial Type*
(arXiv:2607.06581, 2026) sözlüğünden 1669 girdi (`research/literature/cohen-2026-pcf-index.json`, metin çalıştırılmaz).
`python -m lab conjectures run --profile all|<ad>` / `conjectures check --id all`. 4 profil, 2,74 milyon kesir:
- ζ(5) için yeni formül yok (B, olumsuz). Tek eşleşme RM'nin bilinen 64/v = 64ζ(5)+176ζ(3)−273 formülü.
- 101 formülün 96'sı sözlükte ya da klasik, 3'ü eşdeğerlik dönüşümü; **2 aday** (e ile; sınıf C sayısal 70 basamak,
  yenilik E) sözlükte yok. Lemniskat adayı geniş ızgarada ₂F₁ ailesinin özel hali çıktı (bilinen).
- Analiz: `research/failed-attempts/ANALIZ-20261201-conjecture-zeta5-genis-uzay.md`.

**C. Boşluk motoru geriye dönük testi.** `python -m lab gaps --backtest` (`lab/gaps.py: backtest_seed`): ağ yalnız
≤2018 verisiyle, 2019–2025'te ölçüm; 5 grup (boşluk, yol, rastgele, popüler, başlangıç sayısı eşleştirilmiş).
18 tohum × 8 çift: boşluk çiftleri rastgeleden biraz hızlı büyüdü (ln +0,23, p = 0,068; eşleştirilmiş tabana göre
p = 0,088; ivmelenme %23,6 vs %16,7) ama **anlamlı değil**, kalibre öngörüye ulaşma oranı rastgeleden düşük.
Sınıf B: zayıf sinyal → boşluklar keşif kanıtı değil, araştırma sorusu (E). `research/gaps/backtest-2018-all.json`
(birikimli; `weekly-report` haftada 1 tohum ekler). Analiz: `research/failed-attempts/ANALIZ-20261201-gaps-geriye-donuk-test.md`.

**A. Mobil kontrol paneli.** `site/` (statik PWA: manifest, servis çalışanı, simgeler; ana ekrana eklenir),
`lab/dashboard.py` → `dashboard.json` (`python -m lab dashboard`), `.github/workflows/pages.yml` (main'e push ve
daily-research/weekly-report/experiment-runner/istek bittiğinde; repoya commit atmaz, Pages yapıtı yükler).
Adres: https://ramazannsavrann-jpg.github.io/savran-autonomous-discovery-lab/ — sekmeler: Özet (şu an çalışan iş
canlı GitHub API'den, sıradaki işler bu dosyadan), Tarama, Keşif (hipotez/boşluk/formül), Deney, İşler, Rapor.
Güvenlik: `security_check.py`'ye **tek dar istisna** — yalnız `pages.yml`, yalnız `pages: write` + `id-token: write`
(contents read), yalnız resmî Pages action'ları; testlerle sınırları denetleniyor. Playwright (Pixel 7) ile yerelde
denendi: taşma yok, JS hatası yok, manifest + servis çalışanı kayıtlı.

Doğrulama: `python -m pytest -q` → 220 passed · `python scripts/security_check.py` temiz.

## 2026-12-01 (akşam) — C devamı + yeni alan: ödüllü problemler

- **C devamı:** genç tohumlar geriye dönük testten dışlanıyor (`gaps.eligible`: kesimde ≥ 500 eser, κ > 0). 16 tohum:
  boşluk grubu eşleştirilmiş tabana göre p = 0,067 — yine anlamlı değil (B). Panel/rapor dışlananları gösterir.
- **Yeni alan (sahibin isteği): ödüllü araştırma problemleri.** `lab/prizes.py`, `python -m lab prizes` →
  `research/prizes/erdos-catalog.json` (Tao'nun Erdős veritabanı, Apache-2.0; yalnız veri olarak okunur). 1221 problem,
  109 ödüllü, 52 açık ödüllü (~33.000 $). Saldırılabilirlik puanı sezgisel (E). Elle okunan 6 problemin notu var
  (#107, #64, #128, #7 → E; #114, #19 → F). Strateji ve dürüst beklenti: `docs/ODULLU.md`. Panelde Keşif → Ödüllü.
  weekly-report kataloğu her hafta yeniler.

## 2026-12-01 (gece) — para ödüllü yön: denetim yarışmaları takipçisi
- Sahip: "para kazandırmayacaksa yapma". OEIS/"çözülmüş problem" işleri bırakıldı. Ödüllü kaynak araştırması: ARC Prize
  2026 kapandı, AIMO 3 kapandı, Hutter Prize 50 saat hesap ister (F), Kaggle ücretsiz GPU ama rekabet yüksek, Vesuvius
  aylık ~20.000 $ ilerleme ödülü (araç katkıları dahil, E), **denetim yarışmaları** (Code4rena, Cantina) en uygun (E).
- `lab/contests.py`, `python -m lab contests` (günlük) → `research/contests/latest.json`; panelde Keşif → Ödüllü.
  Girişsiz, anahtarsız. Morpho Midnight Adapter (tek açık yarışma) incelendi → katılmama (F, `docs/ODULLU.md`).
- Sahip hesapları (Cantina + KYC) sonra açacak. Uygun yarışma (≥ 1–2 hafta, az bulgu) çıkınca ilk gün incelemeye başla;
  bulgu yalnız doğrulanmış PoC + sahibin onayıyla.

## 2026-12-03 — B, C, A kontrolü + formüllerin otomatik ispatı (YARIM, dal `ccr-ccefcc85-674dtw`)

Sahip B, C, A'yı tekrar istedi: üçü de 2026-12-01'de bitmişti, bugün doğrulandı: panel 200, `dashboard.json`
2026-12-03 04:00 UTC'de üretildi, son workflow'lar başarılı, 227 test geçti, `security_check.py` temiz.

**Yeni: `lab/pcf_proof.py` (Euler tipi indirgeme ile otomatik ispat).** Adımlar:
1. `find_factorial_solution`: p_n + β·q_n = zⁿ·(n+i)!…·H(n) çözümü (tam kesirli doğrusal cebir) + sembolik rekürans kontrolü.
2. Casorati: q_n/D_n = q_0/D_0 + Σ t_k (hipergeometrik seri) → kesir = seri (ispatlı).
3a. exp ailesi: q_n/D_n = μ·Σ z^k/k! + ν + artık; tümevarım adımı sembolik doğrulanır.
3b. rasyonel terimli seri: kısmi kesir → polylog/ζ; indirgenemez paydalı parçalar teleskop olarak sembolik denetlenir.

**Sonuçlar (gerçek çalıştırma, 102 benzersiz kayıtlı formül, ~18 sn):**
- 1 Aralık'ın **2 "sözlükte yok" adayı ispatlandı (A) ve yeni değil**: ikisi de Euler tipi (bilinen serinin kesir hali).
  - a = n²+4n+3, b = −n²(n+3): 2p_n − 3q_n = (n+3)((n+1)!)², q_n/D_n = (Σ_{k≤n+1}1/k! − 1)/3 → v = 3e/(2e−2).
  - a = n²+4n+5, b = 2n(n+2)²: p_n + q_n = (n+1)!(n+2)!(n+3)(n²+9n+16)/16,
    q_n/D_n = Σ_{k≤n+1}(−2)^k/k! + (−2)ⁿ(4n³+40n²+116n+112)/((n+3)!(n²+9n+16)) → v = e²−1.
- e/e² ailesinde 47 formül, ln2/ln3 ailesinde 7 formül tam ispatlandı (A). √3 ailesinde 3 formül: kesir = seri ispatlı,
  serinin kapalı formu yok (t_k rasyonel değil, binom içeriyor).
- Ramanujan Machine ζ(5) formülü: araç kapalı formu tam olarak türetti: S = −273/64 + ζ(5) + 11ζ(3)/4 →
  64/v = 64ζ(5) + 176ζ(3) − 273 (bilinen RM formülü). Ama durum "sayısal tutmadı" yazıyor: **hata değil**, kontrol
  serisi 400 terimde yalnız ~30 basamak doğru (terimler ~n⁻¹³).

**Yarım kalan → 2026-12-07 tamamlandı (aşağıdaki bölüm).** Eski liste kayıt için:
1. `euler_series`: hata tahmini döndür (|son terim|·k); `prove` içindeki 50 basamak eşiğini min(50, güvenilir basamak − 2)
   yap (ya da ζ(5) için daha çok terim/Richardson). Sonra RM ζ(5) formülü "ispatlandı" olmalı.
2. `tests/test_pcf_proof.py` yaz: iki e-adayı ispatlanır; ln2 formülü; bozulmuş H / μ ile sembolik kontrol **düşmeli**
   (negatif test); Apéry ζ(3) (a=(2n+1)(17n²+17n+5), b=−n⁶) → "faktöriyel çözüm bulunamadı".
3. CLI: `python -m lab conjectures check` içinde `pcf_proof.prove` çağır, sonucu her formüle `proof` alanı olarak yaz;
   `research/conjectures/*.json` yeniden üret; panel (`lab/dashboard.py` `_formulas`) ve rapor "ispatlı/Euler tipi" göstersin.
4. `research/failed-attempts/ANALIZ-20261201-conjecture-zeta5-genis-uzay.md`'ye 2 adayın sonucunu ekle (A, yeni değil).
5. Ardından C devamı (madde 3 aşağıda): `text_check` tabanlı boşluk geriye dönük testi (H-C1).
Not: `requirements.txt`'e `sympy` eklendi (ücretsiz; CI'da kuruluyor mu kontrol et).

## 2026-12-07 — PCF otomatik ispatı tamamlandı (haftalık otonom oturum, dal `claude/pcf-ispat-tamamla`)

12-03'teki yarım işin 1–4. maddeleri bitti. Doğrulama: `python -m pytest -q` → 240 passed · `security_check.py` temiz.
- `euler_series` artık güvenilir basamak tahmini döndürür (kuyruk: geometrik ya da cebirsel azalma, ×2 pay). Rasyonel seri
  kapalı formunda eşik = min(50, güvenilir − 2) + mpmath `nsum` ile bağımsız ivmelendirilmiş toplam (≥ 50 basamak şart).
  RM ζ(5) formülü: güvenilir 31, doğrudan uyum 30, ivmelendirilmiş uyum 68 → **ispatlandı (A, bilinen formül)**.
- **Hata bulundu ve düzeltildi:** `verify_solution_symbolic` başlangıç koşullarını denetlemiyordu (β bozulsa da geçiyordu).
  Negatif test yakaladı; D₀, D₁ tam aritmetik kontrolü eklendi. Kayıtlı sonuçlar değişmedi.
- `tests/test_pcf_proof.py` (13 test): iki e-adayı, ln 2, RM ζ(5), Apéry → "faktöriyel çözüm yok", bozulmuş H/β/μ/ν düşer,
  kuyruk tahmini, toplu işaretleme.
- CLI: `conjectures check` her formüle `proof` yazar (`--no-proof` ile atlanır); belge başına `proof_check` özeti.
  `research/conjectures/*.json` yeniden üretildi. Panel (Keşif → Formül) "ispatlı" sütunu ve "Sözlükte yok ama ispatlı"
  bölümü; rapor tablosunda "İspatlı (Euler tipi, A)" sütunu. Euler tipi ispatlanan formül artık "aday" sayılmaz.
- Gerçek sonuç (102 benzersiz formül, ~80 sn): 56 ispatlandı, 3 yalnız kesir = seri, 41 faktöriyel çözüm yok, 2 doğrulanamadı.
  **Açık aday 0.** 12-01'deki iki "sözlükte yok" aday Euler tipi (A, yenilik yok). Not: ikinci adayın değeri e² − 1'dir
  (ANALIZ dosyasında "1 − e²" yazımı hatalıydı, düzeltildi). Bu bir keşif değil, otomatik ispat süzgecinin doğrulanmasıdır.
- sympy CI'da `requirements-dev.txt → requirements.txt` üzerinden kuruluyor; weekly-report de kuruyor.

## 2026-12-14 — H-C1 başlatıldı: metin boşluğu geriye dönük testi (haftalık otonom oturum, dal `claude/h-c1-metin-boslugu-geriye-donuk`)

Sıradaki iş (C devamı b) yapıldı; **sonuç henüz yok** (veri Actions'ta günlük birikecek).
- **Önceden kayıtlı hipotez:** `research/hypotheses/future-technologies/H-future-technologies-002-*.yaml` (durum
  testing, D). Birincil ölçüt veri görülmeden yazıldı: tohum düzeyi işaret-çevirme testi, ort(gap − matched) ln büyüme
  > 0, p < 0,01, ≥ 8 kullanılabilir tohum (8 tohumda en küçük p = 1/256, eşik ulaşılabilir). 5 yaklaşım
  değerlendirmesi dosyada (gömme ve atıf ağı yaklaşımları bütçe nedeniyle F).
- **Kod:** `lab/gaps_text.py` (kesim ≤ 2018 etiket ağıyla aday havuzu, metinde en büyük 2 kardeş, havuzlu oran,
  eşleştirilmiş taban = aynı başlangıç sayısı ama kardeşlere göre eksik değil), `python -m lab gaps --text-backtest`
  (bekleyen tohumlar, birikimli `research/gaps/textbacktest-2018-all.json`), raporda "H-C1" bölümü.
  Testler: `tests/test_gaps_text.py` (7). Toplam 247 passed · `security_check.py` temiz.
- **Yeni workflow `gap-text`** (her gün 06:23 UTC + workflow_dispatch): günde 2 tohum, ~150 OpenAlex araması
  (anahtarlı günlük ücretsiz hakkın ~%15'i; ödeme yöntemi yok → ücret çıkmaz). 18 tohum ≈ 9 gün. Bütün tohumlar
  bitince adım hemen biter; sonuç alındıktan sonra workflow kaldırılabilir (dakika tasarrufu).
  Neden ayrı workflow: `daily-research`'e eklemek 10 dk iş sınırını aşıyordu (tarama ~280 sn; güvenlik denetimi
  15 dk'yı reddetti — doğru davrandı).
- **Pilot (yerel, anahtarsız, 68 istek):** ilk tasarımda küçük kardeş (Mg–S, 44 eser) oranları sıfırladı; düzeltildi,
  pilot sonucu silindi. `research/failed-attempts/ANALIZ-20261214-h-c1-pilot.md`. Li-S tohumu yeni kurala göre
  dışlanır (Σ kardeş 539 < 1.000).
- **Gözlem:** GitHub zamanlı işleri ~15 saat gecikmeli çalışıyor (04:17 cron'lu daily-research 19:00 UTC civarı).
  2026-W50 haftalık raporu bu oturum sırasında henüz üretilmemişti (weekly-report bugün henüz çalışmadı).
- Denetim yarışmaları: `research/contests/latest.json` (12-13) — açık yarışma yok.

## 2026-12-22 — Çalışma kuralları

`CLAUDE.md` içindeki uzun protokol kısaltıldı, iş kapsamı ve test kuralları eklendi (sahibin kararı). Koda ve deneylere dokunulmadı.

## 2026-12-28 — H-C1 kapatıldı: metin boşluğu öngörmüyor (haftalık otonom oturum, dal `claude/h-c1-sonuc-sifir-model`)

- **Sonuç (B, olumsuz):** 18 tohumun hepsi işlendi (`gap-text` 12-15 → 12-28, 429 yok); 9 kullanılabilir tohum (≥ 8 şartı
  sağlandı). Önceden kayıtlı birincil test: ort(gap − matched) = +0,566, **p = 0,090 ≥ 0,01** → hipotez `rejected`.
- **Yeni bulgu:** eşleştirilmiş taban yanlı. Matched adaylar "oran < 1,5" (beklenenden fazla görünen) koşuluyla
  seçildiği için aşağı yönlü ortalamaya dönüyor (matched −0,43, rastgele +0,03). Yeni ağsız araç
  `python -m lab gaps --text-null` (`lab/gaps_text.py`: `select_groups`, `selection_null`, `calibrate_trend_sd`,
  `null_report`): seçim kuralı + sayım gürültüsü tek başına ~0,19 fark üretiyor; gerçek verideki aşırı dağılıma
  (varyans Poisson'un 3 katı) kalibre sıfır modelinde kalan +0,37 için p = 0,061. Önceden kayıtlı değil, yalnız açıklayıcı.
  `select_groups` kayıtlı grupları birebir üretti (0 uyumsuzluk). 12-01 etiket testindeki eşleştirilmiş taban (−0,32)
  büyük olasılıkla aynı yanlılığı taşıyordu.
- Güç analizi: kalan etki için p < 0,01'e ~100 kullanılabilir tohum (~200 tohum, ~100 gün) gerekir → bu yönde veri
  toplama **ertelendi**; boşluk motoru "araştırma sorusu üreticisi" (E) olarak kalır.
- `gap-text` workflow'u kaldırıldı (dakika tasarrufu). Analiz: `research/failed-attempts/ANALIZ-20261228-h-c1-sonuc.md`.
- Testler: 5 yeni (sıfır modeli gerçek etkiyi ayırıyor, etkisizi ayırmıyor; kalibrasyon; CLI). 252 passed ·
  `security_check.py` temiz. Denetim yarışmaları: `research/contests/latest.json` boş (açık yarışma yok).

## 2026-12-29 — YÖN DEĞİŞİKLİĞİ (sahibin kararı): laboratuvar ticari projelere hizmet eder

Sahip, "keşif motoru para getirmiyor" değerlendirmesinden sonra 2. seçeneği seçti: laboratuvar artık kendi başına keşif
aramaz; **AI SaaSavran ve Virtual Chip için araştırma + doğrulama aracı** olur. Γ(1/4) formül avı (H-B1) ve boşluk
motoru beklemeye alındı (kod durur, yeni iş yapılmaz). Kural aynı: bu laboratuvar ana projelere otomatik kod göndermez;
bulgu + önerilen değişiklik yazılır, kod o projenin reposunda ayrı PR ile yapılır.

Öncelik sırası:
1. **AI SaaSavran ölçüm doğruluğu denetimi (ilk iş).** Veri: ai-saasavran `web/site/data/measurements.json` (herkese açık,
   ~190 soru; motor başına çoğu zaman yalnız 2 cevap). Motorda zaten Wilson aralığı + "unclear" eğilim var
   (`engine/src/metrics.ts`, `insights.ts`). Lab'ın katacağı, H-C1'den öğrenilenler:
   (a) aynı soru + aynı motorda haftadan haftaya gerçek tekrar gürültüsü ve aşırı dağılım (cevaplar bağımsız mı?);
   (b) "aralıklar ayrışıyor mu" kuralının gerçek değişimi kaçırma/yanlış alarm oranı (kayıtlı veriden benzetim);
   (c) iyileştirme takibinde ortalamaya dönüş: kötü başlayan marka kendiliğinden "iyileşmiş" görünür mü.
   Çıktı: ölçülmüş sayılar (B) + ai-saasavran için önerilen kural; ücretli API yok, yeni ölçüm yapılmaz.
2. **Rakip ve literatür takibi (AI SaaSavran):** GEO / yapay zekâ arama görünürlüğü makaleleri + rakiplerin resmî
   sayfalarındaki değişiklikler (karşılaştırma sayfaları için 3 aylık fiyat kontrolü hatırlatması). Kötüleme yok.
3. **Virtual Chip bağımsız iddia denetimi:** yeni performans iddialarında aynı istatistik araçları (tekrar ölçüm, CV).

## Sıradaki işler (sırayla)
0. **Sıradaki iş (2026-12-29 sonrası): yukarıdaki "YÖN DEĞİŞİKLİĞİ" madde 1** — AI SaaSavran ölçüm doğruluğu denetimi.
   Önce ölçütü yaz (ör. motor başına tekrar sd'si, mevcut kuralın yanlış alarm oranı), sonra kayıtlı veriyle ölç.
   H-B1 (Γ(1/4)) ve boşluk motoru beklemede.
1. ✓ **Panel yayında (2026-12-01 19:28 UTC):** sahip Pages kaynağını "GitHub Actions" yaptı; `pages` çalışması
   46726526438 başarılı, https://ramazannsavrann-jpg.github.io/savran-autonomous-discovery-lab/ 200 döndü.
2. **Denetim yarışmaları:** `research/contests/latest.json`'a bak; uygunluk puanı > 1 olan yarışma varsa kapsamı oku,
   sahibe tek cümleyle bildir. **Ödüllü problemler (Erdős):** #64 ve #107 literatür kontrolünde F çıktı (ücretsiz hesapla mümkün değil, `docs/ODULLU.md`). Sıradaki: "çözülmüş ama açık görünen" problemleri OpenAlex ile bulmak ve OEIS bağlantılı dizilere terim hesaplamak. Eski plan: #64 ve #107 küçük durumlarının
   literatürde hangi boyuta kadar tarandığını kontrol et (tekrar etme); sonra SAT/yerel arama modülü (izinli deney,
   PR) + kesin doğrulayıcı + Lean sertifikası. Ödül iddiası yok; sonuç yalnız doğrulanmış küçük durum/sınır (E→B).
3. **C devamı:** (a) ✓ genç tohumlar dışlandı. (b) ✓ H-C1 test edildi (2026-12-28, rejected, p = 0,090). (c) ertelendi (güç analizi: ~100 tohum).
   Ölçüt: eşleştirilmiş tabana göre p < 0,01 olmadan boşluklar "öngörü" diye sunulmaz.
4. **B devamı:** yavaş yakınsayan kesirler için Richardson/Bauer–Muir hızlandırma (Γ(1/4), Γ(1/3) uzaylarına giriş);
   karma tabanı {1, ζ(3), ζ(5), π², π⁴}'e genişlet; 2 e-adayını Bauer–Muir ile ₁F₁'e indirmeyi dene.

Önceki liste (sürüyor; madde 1 tamamlandı):
0. **Önce (sahibin onayı, 30 Kasım 23:22):** Virtual Chip tam çip kritik yol teşhisi. Kaynak: ai-saasavran
   `tartisma` dalı, `tartisma/sonuc/2026-11-28-1048-sha-256d-madenci-pipeline-inda-intel-tur.md` (Gemini hakem kararı).
   Soru: DA=1/DA=3 tur düzleştirmesi 4 aşamalı dilimde gecikmeyi −%22–24 düşürüyor ama tam madencide alan başına hız
   yalnız +%0–5 (SYNTH:sky130). Tam çipte frekansı sınırlayan yol SHA turu mu, yoksa giriş/orta aşama, mesaj çizelgesi
   (W) fan-out'u ya da kablolama mı? (sınıf E — test edilmedi)
   - Adım 1: taban tasarımda OpenSTA ile en kötü 20 yolun başlangıç/bitiş register'ları ve net/hücre gecikme oranı.
   - Adım 2: yalnız bundan sonra DA=3 ve DA=1 aynı PNR ayarları ve birden fazla tohumla (ortanca + aralık).
   - Kabul eşiği (değişmedi): PNR fmax ≥ +%8, alan başına hız ≥ +%5, döngü başına enerji ≤ +%5.
   - US10755242 "ertelenmiş A" metni doğrulanamadı (sınıf D); patent metni istek dalıyla alınırsa kontrol et.
1. ✓ **Keşif motoru:** (a) çürütüldü, (b) geriye dönük test ve (c) formül avı genişletmesi 2026-12-01 yapıldı (yukarıda).
2. Önerilerden (research/proposals/) gerçekten ölçülebilir olanı seç: yeni deney modülü (PR) → ilk `novelty: new` adayı.
   Aday yön (sınıf D): H-virtual-chip-002 — tur + takvim kelimesi başına iş birimi modeliyle Virtual Chip enerji tahmini.
3. Pay (share) hedefi için erken red: `H7 < T` koşulunda 61. turda karar (elde/taşma analizi) — önce Lean'de ifade et.
4. Mathematical Discovery için ilk hipotez (ör. Collatz rekor aramasında önbellek/budama) + Lean'de küçük bir lemma.
5. ✓ Zamanlı tetikler kendiliğinden çalışıyor (2026-12-03). Kalan: 60 gün kuralı için aylık kontrol.
6. Rust: yalnız ölçülmüş darboğazda (ör. saf Python SHA-256 → Rust ile tur başına süre), sınıf B karşılaştırma.
