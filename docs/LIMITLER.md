# Limitler ve bilinen kısıtlar

Son kontrol: 2026-11-30. Ücret/limit kuralları değişebilir; karar vermeden önce resmi sayfaya bakın:
<https://docs.github.com/en/billing/concepts/product-billing/github-actions>

## Bütçe kuralları (bu repoda zorunlu)

| Kural | Nerede uygulanır |
|---|---|
| Aylık bütçe 0 USD, ücretli API yok | `config/lab.yaml` + `lab/config.py` + `scripts/security_check.py` |
| Claude/OpenAI vb. SDK importu, API adresi, bağımlılığı yok | `security_check.py` (AST + metin taraması) |
| Yalnız `ubuntu-latest` (standart runner) | `security_check.py` |
| Her job `timeout-minutes` ≤ 10 | `security_check.py` |
| Her workflow'da `concurrency` ve `permissions` | `security_check.py` |
| `matrix`/`strategy` yok (dakika katlanmasın) | `security_check.py` |
| Deney yalnız izin listesinden, parametre yalnız yapılandırmadan | `lab/experiments.py` + CLI |
| Deney başı ≤ 300 sn, toplam ≤ 480 sn | `lab/config.py` + `security_check.py` |

## GitHub Actions (ücretsiz kullanım)

- **Herkese açık (public) repo:** standart GitHub-hosted runner kullanımı ücretsizdir. *Larger runner*'lar
  her zaman ücretlidir — bu yüzden yalnız `ubuntu-latest` kullanılır.
- **Özel (private) repo:** GitHub Free planında aylık dahil dakika sınırlıdır (resmi tabloda Free için
  2.000 dk). Aşım ücretlendirilir ⇒ repo özel yapılırsa tüketimi izleyin.
  Bu laboratuvarın tahmini tüketimi: günlük ~1–2 dk + haftalık 2 × ~2 dk ≈ **ayda 40–80 dk** (+ CI).
  Bu bir tahmindir; gerçek değeri *Settings → Billing → Usage*'dan okuyun.
- **Zamanlama gecikmesi:** `schedule` tetikleri yoğunlukta gecikebilir veya atlanabilir; saat garanti değildir.
- **60 gün kuralı:** herkese açık repolarda 60 gün repo etkinliği olmazsa zamanlanmış workflow'lar
  otomatik devre dışı kalır. Actions sekmesinden yeniden etkinleştirilir. (Bot'un `lab-data` push'ları
  etkinlik sayılmayabilir — buna güvenmeyin.)
- **`GITHUB_TOKEN` ile yapılan push başka workflow'u tetiklemez** (sonsuz döngü koruması); bu istenen davranıştır.
- **concurrency:** aynı grupta en fazla bir çalışan + bir bekleyen olur; üçüncü tetik bekleyeni iptal eder.

## arXiv API

- Ücretsiz, anahtarsız. Kullanım koşulu: istekler arası **≥ 3 sn**, tek bağlantı — yapılandırmada zorunlu.
- Sorgu başına en çok 50 sonuç (bizim sınırımız). Sonuçlar *sınıf E* (doğrulanmamış literatür) sayılır.
- arXiv erişilemezse tarama başarısız olarak günlüğe yazılır; veri uydurulmaz.

## Deney sonuçlarının sınırları (bilimsel dürüstlük)

- Deney sonuçları **sınıf B**'dir: gerçek ölçüm, ama **koştuğu makineye özgü**. GitHub runner'ları paylaşımlı
  sanal makinelerdir; süre ölçümlerinde %10–30 oynama normaldir. Tek çalıştırmadan genel hüküm çıkarılmaz;
  haftalık raporda tekrarlanan çalıştırmalara bakın.
- Mevcut üç deney (sıralama, Monte Carlo π, asal elek) **altyapının doğru çalıştığını kanıtlayan
  referans deneylerdir**; bilinen sonuçları yeniden üretirler, yeni keşif iddiası taşımazlar.
- Alaka puanı basit anahtar kelime sayımıdır; bir makalenin önemli olduğunu kanıtlamaz.

## Bu laboratuvarın yapamadıkları

- Makale tam metni okuma/özetleme (LLM gerektirir → ücretsiz ve yerel bir model eklenmedikçe yok).
- 10 dakikadan uzun ya da GPU gerektiren deneyler.
- Kendi kendine yeni deney kodu yazma: yeni deneyler PR ile, insan onayıyla eklenir.
