# Keşif stratejisi — laboratuvar nasıl yeni hipotez üretir?

Bu laboratuvar tek bir alana (çip, yapay zekâ…) ait değildir. Amacı **yapılmamış olanı bulmak ve sınamaktır**.
Projeler (`projects/*.yaml`) yalnızca hangi literatürün izleneceğini ve sonuçların kime yarayacağını belirler.

## Neden zor? (gerçek engeller)

| Engel | Türü | Bu laboratuvardaki karşılığı |
|---|---|---|
| Yenilik ölçülemez: "kimse yapmadı mı?" sorusuna kesin cevap yok | bilgi | Yeniliği iddia etmek yerine **geriye dönük tahmin testi** ile yöntemin gücünü ölçeriz |
| Makale tam metnini okuyan model yok (sıfır bütçe, LLM yok) | kaynak | Başlık + özet + atıf ağı + sayısal arama; yorumlama değil, **istatistik ve hesap** |
| Hesap sınırı: iş başına 10 dk, GPU yok | kaynak | Küçük ama kesin aramalar; sonuçlar tekrarlanır, kanıtlanabilenler Lean'e taşınır |
| Bilinen sonucu "keşif" sanma riski | yöntem | Keşif kapısı: `novelty: new` + n ≥ 3 + CV < %10 + eşik; bilinenler referans olarak kalır |
| Yanlış pozitif (tesadüf) | istatistik | Rastgele taban çizgisiyle karşılaştırma (lift), yüksek hassasiyetli doğrulama |

## Beş keşif mekanizması

| # | Mekanizma | Ne üretir | Doğrulama | Durum |
|---|---|---|---|---|
| 1 | **Literatür tabanlı keşif (Swanson ABC)**: A–B ve B–C birlikte anılıyor ama A–C hiç anılmıyorsa A–C bağlantısı önerilir | Alanlar arası yeni bağlantı hipotezleri (sınıf E) | **Geriye dönük test**: belirli bir tarihe kadarki kayıtlarla tahmin et, sonraki kayıtlarda gerçekleşme oranını rastgele tahminle karşılaştır | `lab/lbd.py` (yöntem karşılaştırması) + **`lab/gaps.py` (küresel boşluk madenciliği)** — ilk sonuçlar aşağıda |
| 2 | **Sayısal varsayım arama** (Ramanujan Machine yaklaşımı): tam sayı katsayılı sürekli kesirleri tarayıp sınırlarını bilinen sabitlerle eşleştirmek | Matematiksel varsayımlar (sınıf C: sayısal kanıt) | 50+ basamak hassasiyet, rastlantı olasılığı hesabı; ispatlanabilenler Lean'e | **`conjecture_search` deneyi** (izinli) |
| 3 | Program/algoritma arama (FunSearch benzeri, LLM'siz): kesin değerlendiricisi olan problemlerde evrimsel arama | Yeni sezgisel yöntemler / sınırlar | Bilinen en iyi değerle karşılaştırma | sırada |
| 4 | Çelişki tespiti: aynı yöntem için literatürde birbiriyle çelişen nicel iddialar | "Hangisi doğru?" deney önerileri | Bağımsız ölçüm | sırada |
| 5 | Projeler arası aktarım: bir projedeki tekniğin diğerinin probleminde hiç denenmemiş olması | Aktarım hipotezleri | Deney önerisi → ölçüm | sırada |

## Bir sonuç ne zaman "keşif" olur?

1. Hipotez `research/hypotheses/` altında: problem, mevcut yöntem, önerilen yöntem, gerekçe, başarı kriteri,
   deney yöntemi, başarısızlık nedenleri, algoritma tanımı ve sözde kodu dolu.
2. Ölçüm: izinli deneyde n ≥ 3, CV < %10, eşik geçildi (`python -m lab discoveries`).
3. `novelty: new` — literatür taraması ile bilinen bir sonucun yeniden üretimi olmadığı kontrol edildi.
   Kontrol yapılamadıysa sonuç "aday" olarak kalır.
4. Mümkünse formal ispat (Lean) ya da bağımsız yeniden üretim.

Bu koşullar sağlanmadan hiçbir sonuç keşif olarak raporlanmaz.

## İlk ölçümler (2026-12-01)

- **Yöntem karşılaştırması** (iki bağımsız örneklem derlem, geriye dönük test): melez Adamic-Adar × popülerlik en
  iyi; bağımsız derlemde P@50 = 0,153 ± 0,043, popülerlik tabanı 0,110, rastgele ≈ 0,002 (5/6 kesimde önde,
  istatistiksel olarak henüz anlamlı değil). Swanson tarzı NPMI-ABC en zayıf (0,070).
- **Önemli olumsuz sonuç:** küçük örneklemde "yeni" görünen 40/40 çift dünyada zaten biliniyordu
  (`research/failed-attempts/ANALIZ-20261201-lbd-yerel-derlem.md`). Bu yüzden keşif dünyadan kurulan ağla yapılır.
- **Küresel boşluklar** (`research/gaps/2026-12-01.json`, 4 alan, 169 istek): en güçlü aday
  *Li-S batarya ↔ asimetrik süperkapasitör* (öngörülen 614, gözlenen 5, ×102) →
  `research/hypotheses/future-technologies/H-future-technologies-001-*.yaml` (taslak, sınıf E).
- Bu laboratuvar kimyasal deney yapamaz: bu tür hipotezlerde rolü **hipotezi bulmak, gerekçelendirmek ve
  yapaylık kontrolünü yapmaktır**; ölçülebilir olanlar (algoritma, matematik) burada denenir.

## Mekanizma 2 — ilk ölçüm (2026-12-01)

`conjecture_search` (saf Python, ~6 sn): 52.752 polinom sürekli kesir; 8 formül ≥ 70 basamakla doğrulandı.
Hepsi **büyük olasılıkla bilinen**: π, ln 2, ln 3 için klasik Euler/Gauss tipi kesirler ve Catalan sabiti için
a(n) = 3n² + 3n + 1, b(n) = −2n⁴ → 1/(2G) (Ramanujan Machine, Nature 2021 ailesi). Yöntem doğrulandı (2021'de
"yeni" sayılan türden bir sonucu sıfır bütçeyle yeniden buldu); **yeni varsayım henüz yok.** Sıradaki: Ramanujan
Machine'in taramadığı uzaylar (ör. ζ(5), Γ(1/4), log(2)·π birleşimleri, b(n) = s·nᵏ·(n+t)ᵐ), literatür kontrolü.

## Mekanizma 2 — genişletilmiş uzaylar ve otomatik literatür kontrolü (2026-12-01, HANDOFF B)

`python -m lab conjectures run --profile all` → 4 profil, toplam ~2,74 milyon kesir (yerel ~4 dk).
Yeni: ζ(5), Γ(1/4), Gauss/lemniskat ve karma çarpım sabitleri; b(n) = s·nᵏ·(c·n+t)ᵐ ve Apéry tipi simetrik uzay;
iki sabitli karma eşleşme (LLL); eşdeğerlik indirgemesi; **Cohen 2026 PCF sözlüğüyle otomatik kuyruk karşılaştırması**
(`lab/pcf_literature.py`, `python -m lab conjectures check`).
Sonuç: ζ(5) için yeni formül yok (olumsuz, ölçülmüş); 101 doğrulanmış formülün 96'sı sözlükte ya da açıkça klasik,
3'ü bilinen formun eşdeğerlik dönüşümü, **2 aday** (e ile ilgili) sözlükte bulunamadı (sınıf C sayısal, yenilik E;
büyük olasılıkla ₁F₁ ailesinin dönüşümleri). Ayrıntı: `research/failed-attempts/ANALIZ-20261201-conjecture-zeta5-genis-uzay.md`.
