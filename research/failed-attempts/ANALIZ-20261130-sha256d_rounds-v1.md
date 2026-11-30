# Başarısız deneme (analiz): sha256d_rounds ilk sürüm — adil olmayan uygulama

- Tarih: 2026-11-30 · Hipotez: H-virtual-chip-001 · Ortam: yerel, doğrudan çağrı (deney motoru dışında)
- Gözlem: erken red yöntemi tur sayısını 125 → 122'ye indirdiği hâlde **daha yavaş** ölçüldü:
  early 321 µs/nonce, pre3 302 µs/nonce (tek ölçüm).

## Analiz

Yöntem değil, uygulama adil değildi: erken red yolu ikinci hash için mesaj takviminin 64 kelimesini de
hesaplıyordu (yalnız 61 gerekir) ve ikinci bloğun nonce'tan bağımsız W16, W17 kelimeleri her nonce'ta
yeniden hesaplanıyordu. Saf Python'da takvim hesabı tur hesabı kadar pahalıdır; tasarruf ek yüke gömüldü.

Düzeltme: takvim yalnız gereken kelimeler için (W18..W63 ve ikinci hash'te W16..W60), W16–W17 önceden.
Düzeltmeden sonra doğrudan 5 tekrarda early/midstate 1,094 ± 0,056; deney motorunda n=3: 1,041 ± 0,101
(gürültü içinde). Ders: tur sayısı kazancını süreye çevirmeden önce tüm yolların "gerekmeyen iş"
yapmadığı denetlenmeli; saf Python süresi donanım kazancının vekili değildir.

## Yeni hipotez

Süre yerine **iş birimi** (tur + takvim kelimesi) sayılmalı; donanım tarafında (Virtual Chip) bu
sayılar enerji modeline bağlanmalı (H-virtual-chip-002, sınıf D).
