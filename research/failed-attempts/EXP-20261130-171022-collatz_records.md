# Başarısız deney: EXP-20261130-171022-collatz_records

- Deney: collatz_records (mathematical-discovery)
- Durum: incorrect
- Parametreler: `{"start": 1, "stop": 3000000}`
- Kod parmak izi: 5b049d20e9545e60

## Hata

```
OEIS A006877 ile karşılaştırıldı
```

## Analiz

Algoritma doğruydu; doğruluk kontrolü hatalıydı. Kodda saklı OEIS A006877 listesi 837799'da bitiyor, deney ise 3.000.000'a kadar tarayıp 48 rekor buldu. Kontrol bütün listeyi bilinen 44 değerle karşılaştırdığı için 'incorrect' verdi. Düzeltme: karşılaştırma yalnız bilinen aralıkta yapılıyor (837799'a kadar). Düzeltmeden sonra aynı deney 'ok' sonucu verdi. Ders: doğruluk kontrolündeki referans verinin kapsadığı aralık da kontrol edilmeli.
