# Android'den yönetim (GitHub Mobile)

Bilgisayar gerekmez; laboratuvar GitHub Actions'ta çalışır, telefon okuma/başlatma/onay içindir.
Gerekenler: **GitHub Mobile** (Google Play, ücretsiz) ve bir tarayıcı (Chrome). Uygulamada olmayan bir
işlem için `github.com`'u tarayıcıda açın (gerekirse menü → "Masaüstü sitesi").

> Not: Bu adımlar belgelere göre yazıldı; bu oturumda telefonda denenmedi. Bir adım uygulamada
> farklı görünüyorsa tarayıcı yolu her zaman çalışır.

## Mobil kontrol paneli (en kolay yol)

Adres: **https://ramazannsavrann-jpg.github.io/savran-autonomous-discovery-lab/**

- Chrome'da açın → menü (⋮) → **Ana ekrana ekle** (ya da sayfanın altındaki "Ekle" düğmesi). Uygulama gibi açılır.
- Sekmeler: **Özet** (şu an çalışan iş, sıradaki işler, sayılar), **Tarama**, **Keşif** (hipotezler / boşluklar /
  formüller), **Deney** (sonuçlar, tekrarlı ölçüm istatistiği, başarısızlıklar), **İşler** (workflow durumu, canlı),
  **Rapor** (son haftalık rapor).
- Veri: her Actions çalışmasından sonra `pages` workflow'u `dashboard.json`'u yeniden üretir ve yayınlar (repoya
  commit atmaz). "İşler" sekmesindeki canlı durum doğrudan GitHub'dan gelir (anahtarsız; saatte 60 istek sınırı).
- Ücretsiz: repo herkese açık, GitHub Pages ve Actions herkese açık repolarda ücretsizdir.

## Ne nerede?

| İstek | Yol |
|---|---|
| **Araştırma kayıtları** | Repo → *Code* → `research/inbox/<tarih>/<proje>.md` (Markdown olarak okunur) |
| **Haftalık rapor** | `reports/weekly/<YYYY-Www>.md` — ayrıca weekly-report çalışmasının *Summary* sayfasında |
| **Deney sonuçları** | `research/experiments/EXP-….json` · geçmiş: `research/results/<deney>.jsonl` |
| **Başarısız deneyler** | `research/failed-attempts/` (silinmez; "Analiz" bölümü doldurulur) |
| **Hipotezler** | `research/hypotheses/<proje>/` |
| **İş akışı durumu** | Repo → *Actions* sekmesi (yeşil ✓ başarılı, kırmızı ✗ başarısız) |
| **Hata kayıtları** | Başarısız çalışma → başarısız adım → günlük. Özet: `research/actions-log.jsonl`, tarama hataları: `research/scan-log.jsonl`, haftalık raporun "Tarama hataları" ve "Kaynak kullanımı" bölümleri |

## Deney başlatma

*Actions* → **experiment-runner** → **Run workflow** → `experiment` listesinden seçin
(`scheduled` = programlı deneylerin hepsi) → aynı ölçümü tekrar istiyorsanız `force` işaretleyin → **Run workflow**.
Liste yalnız `config/lab.yaml`'daki izinli deneyleri içerir; başka bir şey çalıştırılamaz.
Aynı yolla `daily-research` (hemen tarama) ve `weekly-report` (`week` alanına ör. `2026-W48`) başlatılır.

## PR onayı (birleştirme kararı sizde)

GitHub Mobile → repo → *Pull requests* → PR → *Files changed* ile inceleyin → **ci** kontrolü yeşil mi bakın →
**Merge**. Kırmızıysa birleştirmeyin; Claude'a "PR'daki ci hatasını düzelt" yazın.

## Bildirimler

GitHub Mobile → *Profil → Settings → Notifications*: *Actions* için başarısız çalışma bildirimlerini açın.

## Ayar değiştirmek (ör. yeni sorgu)

`main`'de doğrudan düzenlemeyin. Tarayıcıda dosyayı açın (ör. `projects/virtual-chip.yaml`) → kalem →
**"Create a new branch for this commit and start a pull request"** → `ci` yeşilse birleştirin.

## Claude ile devam

Claude uygulamasında bu repoyu seçip "HANDOFF.md'yi oku ve sıradaki işten devam et" yazın. Claude ayrı
dalda çalışır ve PR açar; `main`'e birleştirme yine sizin onayınızla olur.
