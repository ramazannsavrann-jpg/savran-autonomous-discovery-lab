# Limitler ve bilinen kısıtlar

Son kontrol: 2026-11-30. Ücret ve limitler değişebilir; karar öncesi resmi sayfalara bakın.

## Sıfır bütçe kuralları — nerede uygulanıyor?

| Kural | Uygulayan |
|---|---|
| `paid_apis_allowed` daima `false` | `lab/config.py` (true görürse yükleme durur) + `security_check.py` |
| Ücretli LLM SDK importu / API adresi / bağımlılığı yok | `security_check.py` (AST + metin) |
| Yalnız `ubuntu-latest`, her job `timeout-minutes` ≤ 10, matrix yok | `security_check.py` |
| Her workflow'da `concurrency` ve üst düzey en az `permissions` | `security_check.py` |
| Bot yalnız `research/` ve `reports/` commit'ler | `scripts/commit_data.sh` + `security_check.py --bot-diff` |
| Yalnız izinli deney; tek deney ≤ 480 sn, programlıların toplamı ≤ 480 sn | `lab/experiments/runner.py`, `lab/config.py`, `security_check.py` |
| Tarama başına en çok 80 dış istek (şu an 60 sorgu), istekler arası ≥ 3 sn; rakip ölçümü en çok 50 istek | `config/lab.yaml` + `lab/http.py` |

## GitHub Actions

- **Herkese açık repo:** standart GitHub-hosted runner ücretsizdir; *larger runner* her zaman ücretlidir
  (bu yüzden yalnız `ubuntu-latest`). Kaynak: [GitHub Actions faturalama](https://docs.github.com/en/billing/concepts/product-billing/github-actions)
- **Özel repo:** GitHub Free'de aylık dahil kota **2.000 dakika** (resmi tablo). Ödeme yöntemi yokken kota
  bitince işler durur, ek ücret çıkmaz. *Not:* GitHub API'si bu repoyu şu an **herkese açık** gösteriyor;
  özel yapılırsa kota devreye girer.
- **Tahmini tüketim:** tarama ~1–2 dk/gün, rapor ~1 dk/hafta, deney ~1–2 dk/hafta ⇒ ≈ **35–75 dk/ay**
  + her push'taki CI (~1 dk). Her iş dakikaya yukarı yuvarlanır. Gerçek değer: *Settings → Billing*;
  laboratuvarın kendi kaydı: `research/actions-log.jsonl` (CI hariç).
- **Zamanlama gecikir:** `schedule` tetikleri yoğunlukta gecikebilir ya da atlanabilir.
- **60 gün kuralı:** herkese açık repoda 60 gün **repo etkinliği** olmazsa zamanlanmış workflow'lar kendiliğinden
  kapanır; *Actions* sekmesinde uyarı çıkar, oradan yeniden açılır. Bot commit'lerinin etkinlik sayılıp
  sayılmadığından emin değiliz; buna güvenmeyin, ayda bir *Actions* sekmesine bakın.
- `GITHUB_TOKEN` ile yapılan push başka workflow tetiklemez (bot commit'leri CI çalıştırmaz; döngü olmaz).
- **concurrency:** aynı grupta en çok bir çalışan + bir bekleyen olur; üçüncü tetik bekleyeni iptal eder.

## Veri kaynakları (hepsi ücretsiz, anahtarsız)

| Kaynak | Kural / sınır | Güvenilirlik etiketi |
|---|---|---|
| arXiv API | istekler arası ≥ 3 sn (bizde zorunlu) | `preprint` — hakemsiz ön baskı |
| Crossref REST | `mailto` ile "polite pool"; bizim hızımız 3 sn'de 1 istek | `indexed-publication` — DOI kayıtlı |
| GitHub arama | anahtarsız dakikada 10 arama; tarama başına 8 istek | `open-source-code` — kod **çalıştırılmaz** |
| OpenAlex | anahtarsız, `mailto` ile; son 2 yılın en çok atıf alanları | `indexed-publication` + atıf sayısı |
| Zenodo (CERN) | anahtarsız; açık veri/yazılım kayıtları | `open-dataset` — dosyalar indirilmez |
| Hugging Face Hub | anahtarsız; model/veri seti kayıtları (indirme, beğeni, lisans) | `model-hub` — model indirilmez |
| Resmî akışlar (RSS/Atom) | RISC-V, NIST, GitHub changelog, RFC Editor, HF/OpenAI/DeepMind/Google Research blogları, MIT News, Quanta | `official-doc` — yalnız proje anahtar kelimesiyle eşleşenler |

**OpenAlex fiyatlandırması (2026):** OpenAlex kullanım bazlı fiyatlandırmaya geçti; anahtarsız kullanımda küçük günlük
ücretsiz hak var, ücretsiz API anahtarıyla 10 katı ([fiyatlandırma](https://help.openalex.org/access/pricing/)).
Bu laboratuvarda anahtar/hesap/ödeme yöntemi olmadığı için **ücret çıkması mümkün değildir**; hak dolarsa istek
reddedilir ve hata kaydedilir. Resmî maliyet (1.000 istek başına): arama $1, filtre/liste $0,10, `group_by` (liste) $0,10, tek kayıt ücretsiz. Günlük hak: anahtarsız $0,10, ücretsiz anahtarla $1 (kart gerekmez; bitince 429, ücret yok). Bizim kullanım: günlük tarama ≈ $0,008, haftalık boşluk madenciliği ≈ $0,02–0,04. Ücretli planlar ($5.000+/yıl) gerekmez. Haftalık boşluk
madenciliği ≤ 150 istek (config `discovery.gap_max_requests`).

Denenip eklenmeyenler (2026-11-30): Semantic Scholar (anahtarsız 429), NIST CSRC yayın akışı (404),
PyTorch ve Lean blog akışları (404). Tam tarama 60 istek ≈ 3–4 dk (sınır 80).

Bir kaynak hata verirse tarama durmaz; hata `research/scan-log.jsonl`'a ve haftalık rapora yazılır.
Veri uydurulmaz. Tüm dış kayıtlar sınıf **E** (doğrulanmamış girdi) sayılır.

## İstek dalı yöntemi

GitHub Actions üzerinden sayfa indirme (KURULUM §5). Yalnız https, herkese açık IP, URL başına 5 MB,
istek başına en çok 10 URL / 20 MB, 10 dk iş sınırı. Her istek ~1 dk Actions süresi harcar. İçerik çalıştırılmaz.
Sitelerin kullanım koşulları geçerlidir; toplu kazıma için kullanılmaz.

## Deney motorunun sınırları

- İzolasyon **yumuşak kum havuzudur**: ayrı süreç, `python -I`, temiz ortam (gizli değişken görünmez),
  CPU/bellek/dosya sınırı, süre aşımı, süreç içinde ağ ve alt süreç kapalı. İşletim sistemi seviyesinde
  izolasyon **değildir**; bu yüzden yalnız repodaki, onaylı ve importları denetlenmiş modüller çalışır.
- Bellek sınırı `RLIMIT_AS`'tir (sanal bellek); çok iş parçacıklı kütüphaneler bu sınıra erken takılabilir.
- Ölçümler **sınıf B**'dir ama makineye özgüdür. Paylaşımlı runner'larda süre %10–30 oynar; yerel ve
  Actions ölçümleri birbiriyle karşılaştırılmaz (raporda ortam sütunu var).
- Aynı kod + aynı parametre daha önce başarıyla çalıştıysa deney tekrar çalışmaz. Bu yüzden yerelde
  ölçülmüş bir deney programlı Actions çalışmasında **atlanır**; Actions'ta ölçmek için elle `force` seçin.

## Yapılamayanlar (şimdilik)

- Makale tam metni okuma/özetleme (LLM gerekir; ücretsiz yerel model eklenmedi).
- 10 dakikadan uzun, GPU gerektiren ya da ağ kullanan deneyler.
- Otomasyonun kendi kendine yeni deney kodu yazıp çalıştırması: yeni deney yalnız PR + onayla.
- Rust henüz eklenmedi (yalnız ölçülmüş darboğazda). Lean 4 yalnız çekirdek (mathlib yok); mathlib gerektiren
  ispatlar 10 dk CI sınırını zorlayabilir (önbellekli mathlib indirme ~2–4 dk).

## Kendi veri deposumuz (research/store/)

Dış API'den bir kez alınan yanıt `research/store/<kaynak>/` altında gzip olarak saklanır; aynı sorgu `store_ttl_days`
(90 gün) boyunca yeniden istenmez. API anahtarı dosyaya ya da anahtara girmez. Lisans: OpenAlex ve arXiv üst verisi
CC0 (yeniden dağıtım serbest). Not: Crossref özetleri yayıncıya ait olabilir; herkese açık repoda kısaltılmış
(≤1200 karakter) tutuluyor — repo özel değilse bu ileride yalnız başlık/DOI'ye indirilmelidir.

Boyut politikası (sıfır bütçe): repo toplamı < 300 MB → git'te kalır (2026-12-01: 3,9 MB). Aşılırsa aylık
`.jsonl.gz` arşivleri **GitHub Releases** varlıklarına (dosya başına 2 GB, ücretsiz) taşınır; daha büyük ve kalıcı
arşiv gerekirse **Zenodo** (kayıt başına 50 GB, ücretsiz, DOI). Tam OpenAlex anlık görüntüsü (yüzlerce GB) bu
altyapıya sığmaz; seçici önbellek yeterlidir.
