# Analiz — boşluk motorunun geriye dönük testi (HANDOFF C, 2026-12-01)

Kayıt: `research/gaps/backtest-2018-all.json` (18 tohum, birikimli), günlük dosyalar `backtest-2018-<tarih>.json`.
Komut: `python -m lab gaps --backtest [--seed …] [--cutoff 2018]`. Kanıt sınıfı **B** (gerçek veriyle ölçüm), ~1.200 OpenAlex isteği.

## Yöntem
1. Her tohum A için ağ **yalnız publication_year ≤ 2018** verisiyle kurulur (komşular, iki adımlı yürüyüş,
   A–C birlikte geçme). Sızıntı yok: aday seçimi ve puanlar kesimden önceki veriye dayanır.
2. Havuz: yürüyüş puanı en yüksek 40 aday C. Beş grup (her biri 8 çift): **boşluk** (öngörülen/gözlenen oranı en
   yüksek), **yol** (klasik LBD puanı), **rastgele**, **popüler**, **eşleştirilmiş** (her boşluk çiftine kesim öncesi
   sayısı en yakın aday — düşük başlangıç sayısının "ortalamaya dönüş" büyümesini ayırmak için).
3. Ölçüm (2019–2025): büyüme = ln(A–C payı sonra / önce); ivmelenme = pay ≥ 2× ve ≥ 5 eser; kapanma = sonraki
   pay ≥ 0,5 × kalibre öngörü (κ = havuz ortancası, yalnız kesim öncesi).

## Sonuç (144 çift / grup)
| Grup | Kapandı | İvmelendi | Ort. ln büyüme | p (rastgeleden iyi, büyüme) |
|---|---|---|---|---|
| boşluk | 37 (%25,7) | 34 (%23,6) | −0,127 | 0,068 (eşleştirilmiş tabana göre 0,088) |
| yol | 50 (%34,7) | 23 (%16,0) | −0,254 | 0,237 |
| rastgele | 44 (%30,6) | 24 (%16,7) | −0,360 | — |
| popüler | 31 (%21,5) | 16 (%11,1) | −0,367 | 0,511 |
| eşleştirilmiş | 70 (%48,6) | 15 (%10,4) | −0,320 | — |

- Boşluk çiftleri sonraki yıllarda rastgele çiftlerden **biraz daha hızlı büyüdü** (ln farkı +0,23 ≈ %26 daha hızlı
  pay artışı; ivmelenme %23,6 vs %16,7, Fisher p = 0,093). Tohum bazında 18'in 12'sinde boşluk > eşleştirilmiş taban
  (işaret testi p ≈ 0,12).
- **Hiçbiri %5 düzeyinde anlamlı değil.** "Kalibre öngörüye ulaşma" (kapanma) ölçütünde boşluk grubu rastgeleden
  kötü (%25,7 vs %30,6): büyük boşluklar büyüse de öngörülen seviyeye yaklaşmıyor.
- Sınıflandırma: **B — zayıf sinyal, anlamlı değil.** Boşluk motoru geleceği rastgeleden belirgin biçimde iyi öngörmüyor;
  bulduğu boşluklar keşif kanıtı değil, yalnız araştırma sorusu (E) olarak kalır.

## Hatalar / kör noktalar
1. İlk ölçüt (öngörülen orana ulaşma, kalibrasyonsuz) hiç gerçekleşmedi: yol öngörüsü gerçek oranı ~7–30× abartıyor
   (κ ortancası 0,15–0,9). Kalibrasyon eklendi.
2. Genç kavramlar (large language models, federated learning) 2018'de neredeyse yok → κ = 0, karşılaştırma anlamsız;
   gelecekte yaşı < 5 yıl olan tohumlar dışlanmalı.
3. OpenAlex anahtar kelimeleri geriye dönük atanıyor (bugünkü sınıflandırıcı) — bütün gruplar için aynı olduğundan
   karşılaştırmayı bozmaz ama mutlak sayıları etkiler.
4. Grup başına 8 çift küçük; birikimli dosya her hafta 1 tohum ekler (`weekly-report`), güç zamanla artar.

## Yeni hipotezler
- H-C1 (D): Boşluk oranı yerine "kardeş kavram tabanlı metin boşluğu" (`text_check`) geleceği daha iyi öngörür —
  aynı geriye dönük çerçeveyle test edilmeli (metin sayımı publication_year filtresiyle).
- H-C2 (E): Büyüme tahmini için tohumun yaşı ve alanın genel büyümesiyle normalize edilmiş model (Poisson GLM).

## Güncelleme (aynı gün): genç tohumlar dışlandı
Kesimde < 500 eseri olan ya da κ = 0 olan tohumlar (federated learning, large language models) adil test edilemez;
özetten çıkarıldı (`gaps.eligible`). 16 tohum, 128 çift/grup: boşluk ort. ln büyüme +0,028, rastgele −0,157
(p = 0,10), eşleştirilmiş taban −0,182 (p = 0,067); ivmelenme %26,6 vs %18,0 (p = 0,066). **Sonuç değişmedi:
zayıf sinyal, %5 düzeyinde anlamlı değil (B).**
