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
| 1 | **Literatür tabanlı keşif (Swanson ABC)**: A–B ve B–C birlikte anılıyor ama A–C hiç anılmıyorsa A–C bağlantısı önerilir | Alanlar arası yeni bağlantı hipotezleri (sınıf E) | **Geriye dönük test**: belirli bir tarihe kadarki kayıtlarla tahmin et, sonraki kayıtlarda gerçekleşme oranını rastgele tahminle karşılaştır | yazılıyor |
| 2 | **Sayısal varsayım arama** (Ramanujan Machine yaklaşımı): tam sayı katsayılı sürekli kesirleri tarayıp sınırlarını bilinen sabitlerle eşleştirmek | Matematiksel varsayımlar (sınıf C: sayısal kanıt) | 50+ basamak hassasiyet, rastlantı olasılığı hesabı; ispatlanabilenler Lean'e | yazılıyor |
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
