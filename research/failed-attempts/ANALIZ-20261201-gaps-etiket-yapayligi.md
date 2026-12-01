# Başarısız deneme (analiz): etiket düzeyinde boşluk ≠ gerçek boşluk

- Tarih: 2026-12-01 · Modül: `lab/gaps.py` · Hipotez: H-future-technologies-001 (→ rejected)

## Ne oldu

Küresel boşluk madenciliği "Li-S batarya ↔ asimetrik süperkapasitör" için ×102 boşluk verdi (yol öngörüsü 614,
OpenAlex **anahtar kelime** kesişimi 5). Elle kontrol:

| Ölçü | Sonuç |
|---|---|
| Tam metin "lithium-sulfur" ∧ "supercapacitor" | 8.153 eser |
| Başlık+özet Li-S ∧ süperkapasitör | %2,09 — kardeşler Li-ion %2,49, Na-ion %2,12, Zn-ion %4,20 |
| Başlık+özet Li-S ∧ asimetrik süperkapasitör | %0,03 — kardeşler %0,06–0,11; Poisson p ≈ 0,05–0,09 |

Sonuç: boşluğun büyük kısmı **etiketleme yapaylığı** (OpenAlex her esere birkaç anahtar kelime atar). Kalan fark
anlamlı değil. Hipotez çürütüldü.

## Ders ve düzeltme

1. Etiket sayımı yalnız aday üretimi içindir; karar metin düzeyinde verilir.
2. Karşılaştırma tabanı **kardeş kavramlar** olmalı (aynı baş isim, alt/üst tür hariç). Ara kavramlar (ör. "cycling
   stability") her makalede geçtiği için tabanı şişirir: ilk sürümde 30 adayın neredeyse tamamı yanlışlıkla
   "doğrulandı" çıktı.
3. `text_check` artık otomatik: kardeş tabanı + Poisson; kardeş yoksa en fazla "aday".
   Yeni çalıştırma (6 alan, 30 aday): 16 yapaylık, 7 zayıf, 2 aday, 5 "kardeşlerine göre anlamlı derecede az
   çalışılmış" — bunların biri (kuantum hata düzeltme ↔ blockchain) tek ve tuhaf bir kardeşe dayandığı için şüpheli.

## Yeni hipotez yönü

Perovskit güneş hücresi ↔ organik fotovoltaik kavramları (fullerensiz alıcılar, yığın heteroeklem, konjuge
polimerler): kardeşlerine (organik, boya duyarlı, tandem hücreler) göre 4–12 kat az birlikte çalışılmış (sınıf E).
