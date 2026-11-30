# HANDOFF — devir notu

> Bu dosya, işi bir sonraki oturuma (insan ya da Claude) devretmek içindir.
> Yeni oturum: önce `CLAUDE.md`, sonra bu dosya, sonra `docs/GOREV.md`.

Son güncelleme: 2026-11-30 · dal: `claude/savran-discovery-lab-tasks-m302sa`

## Önemli not: v0.1 bu oturumda yazıldı

Görev "v0.1 çekirdeği hazır ve denendi" diyordu, ancak GitHub'daki repo **tamamen boştu**
(commit, dal, dosya yoktu; `CLAUDE.md`, `HANDOFF.md`, `docs/GOREV.md`, `config/lab.yaml` dahil).
Bu yüzden minimal bir v0.1 çekirdeği bu oturumda sıfırdan yazıldı. Başka bir yerde daha eski bir
v0.1 varsa, birleştirmeden önce karşılaştırılmalıdır.

## Durum

| # | İş | Durum | Kanıt |
|---|---|---|---|
| 0 | v0.1 çekirdek: config, journal, research, experiments, report | tamam | 3 deney yerelde koştu; gerçek arXiv taraması 30 makale getirdi |
| 1 | CLI (`python -m lab …`) | tamam | `tests/test_cli.py` (10 test) |
| 2 | Haftalık rapor | tamam | `tests/test_report.py` (6 test), elle üretilen örnek rapor |
| 3 | Ağsız pytest testleri | tamam | **67/67 geçti**; soket engeli `conftest.py`'de, engelin çalıştığı ayrıca test ediliyor |
| 4 | `scripts/security_check.py` | tamam | 15 test (ihlal enjeksiyonu dahil); repo temiz |
| 5 | 4 workflow (ci, daily-research, weekly-report, experiment-runner) | yazıldı, **GitHub'da henüz koşmadı** | security_check + actionlint 1.7.12 temiz; `data_branch.sh` yerel bare repo ile test edildi |
| 6 | docs/KURULUM.md, ANDROID.md, LIMITLER.md | tamam | — |

### Doğrulanmamış olanlar (dürüstlük notu)

- Workflow'lar gerçek GitHub Actions ortamında **hiç çalıştırılmadı**. `schedule` tetikleri yalnızca
  `main`'de çalışır; PR birleşince ilk iş `experiment-runner`'ı elle tetiklemek olmalı.
- `lab-data` dalına push, `GITHUB_TOKEN` + `contents: write` ile tasarlandı; repo/kuruluş ayarı
  yazmayı engelliyorsa ilk çalıştırmada görülecek (bkz. `docs/KURULUM.md` §3).
- `docs/ANDROID.md`'deki GitHub Mobile adımları telefonda denenmedi.

### Ölçülen referans sonuçlar (sınıf B, bu oturumun konteynerinde, Python 3.13)

- `prime_sieve` (n=10⁶): yalnız-tek 2,4×, bytearray dilimleme 4,0× hızlı (düz=1); üç varyant da 78.498 buldu.
- `monte_carlo_pi`: aynı integrandda kaba MC'ye göre varyans oranı antitetik ≈5,7×, tabakalı ≈3×10⁹
  (tabaka başına 1 örnek ⇒ hata ~n^-1.5; beklenen, yeni bir keşif değil).
- `sorting_benchmark`: yerleşik Timsort her boyutta en hızlı; tüm algoritmalar doğru.

Bunlar altyapı doğrulama deneyleridir; bilinen sonuçları yeniden üretir.

## Sıradaki işler

1. PR'ı incele ve birleştir; sonra Actions'tan `experiment-runner` → `daily-research` → `weekly-report`
   sırasıyla elle tetikleyip `lab-data` dalının oluştuğunu doğrula. Sonucu bu dosyaya yaz.
2. Gerçek bir araştırma sorusu seç (ör. bir algoritma darboğazı) ve ilk **keşif** deneyini ekle
   (KURULUM §5); referans deneylerden farkı: bilinmeyen bir sonucu ölçmesi.
3. Deney tekrarlarından istatistik: haftalık raporda aynı deneyin çalıştırmaları arası ortalama/sapma
   ve önceki haftaya göre gerileme uyarısı.
4. Literatür → hipotez bağlantısı: yüksek puanlı makaleleri `docs/HIPOTEZLER.md`'ye (sınıf D/E) aktarma şablonu.
5. Ücretsiz ek kaynaklar (ör. Semantic Scholar/OpenAlex anahtarsız uçları) — kullanım koşulları
   okunup `LIMITLER.md`'ye yazıldıktan sonra.
6. 60 gün etkinlik kuralına karşı önlem (LIMITLER.md): aylık hatırlatma ya da durum kontrolü.

## Başarısız denemeler / öğrenilenler

- İlk Monte Carlo karşılaştırması adil değildi (düz yöntem farklı bir fonksiyonu örnekliyordu);
  aynı integrand üzerinde `crude_integral` tabanı eklendi, oranlar ona göre hesaplanıyor.
- Workflow'larda `run: … "research: tarih"` gibi `: ` içeren düz YAML değerleri ayrıştırma hatası
  veriyor; `security_check.py` bunu yakaladı, mesajlar düzeltildi.
- Bu oturumda `main`'e başlangıç commit'i atma denemesi izin politikası tarafından engellendi;
  `main` dalını kurucu oluşturmalı ya da izin vermeli.
