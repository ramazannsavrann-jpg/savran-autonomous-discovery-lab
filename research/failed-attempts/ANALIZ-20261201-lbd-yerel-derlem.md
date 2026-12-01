# Başarısız deneme (analiz): küçük örneklem derlemle literatür tabanlı keşif

- Tarih: 2026-12-01 · Modül: `lab/lbd.py` · Veri: OpenAlex rastgele örneklem, 12 alan, 2012–2025
- Derlem A (seed 7): 2012 eser · Derlem B (seed 1234, bağımsız): 2021 eser · ortak eser: 0

## Ne denendi

Swanson ABC yaklaşımı ve 4 alternatif bağlantı tahmin yöntemi, geriye dönük test (kesim 2018–2023, P@50):

| Yöntem | Derlem A ort. | Derlem B ort. (bağımsız) |
|---|---|---|
| NPMI-ABC (Swanson tarzı) | 0,120 | 0,070 |
| Ortak komşu | 0,197 | 0,130 |
| Adamic-Adar | 0,193 | 0,087 |
| Popülerlik (taban) | 0,140 | 0,110 |
| **Melez (AA × log pop.)** | **0,283** | **0,153** (5/6 kesimde > popülerlik, işaret testi p ≈ 0,11) |
| Rastgele | ≈ 0,002 | ≈ 0,002 |

Melez yöntem A'da seçildi; B'deki küçülme (2,0× → 1,4×) seçim yanlılığının ölçüsüdür.

## Neden keşif için başarısız

Canlı tahminlerin ilk 15'i ve Adamic-Adar ilk 40'ı dünya literatüründe (OpenAlex, ~298 M eser) sorgulandı:
**40/40 çift dünyada zaten birlikte anılıyor (423 – 210.254 eser).** Küçük örneklemde "birlikte geçmeyen"
ilişkili çift, dünyada çoğunlukla bilinen bağlantıdır. Geriye dönük testteki isabet de büyük ölçüde
"bariz bağlantının ileride görünmesi"dir (popülerlik bileşeni).

## Ders ve yeni yöntem

Tahmin isabeti ≠ keşif. Keşif için ağ dünyadan kurulmalı: `lab/gaps.py` (OpenAlex `group_by=keywords.id`,
istek başına ~$0,0001) — yol modeli öngörüsü ile gerçek birlikte anılma karşılaştırılır. İlk çalıştırmada
gerçek boşluk adayları çıktı (ör. Li-S ↔ asimetrik süperkapasitör: öngörülen 614, gözlenen 5).
`lbd.py` derlemi ve geriye dönük test, yöntem karşılaştırması için tutuluyor.
