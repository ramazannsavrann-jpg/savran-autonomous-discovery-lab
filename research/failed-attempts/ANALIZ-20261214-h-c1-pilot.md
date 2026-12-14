# ANALİZ 2026-12-14 — H-C1 pilotu: küçük kardeş tabanı oranları sıfırlıyor

**Bağlam:** H-future-technologies-002 (kardeş tabanlı metin boşluğu geleceği öngörür mü). İlk tasarım yerelde,
anahtarsız OpenAlex ile tek tohumda denendi (`lithium-sulfur batteries`, kesim 2018, 68 istek). Sonuç **karar için
kullanılmadı**; yalnız yöntem hatasını bulmak için.

## Ne oldu (gerçek ölçüm, sınıf B — yöntem düzeyinde)
- Kardeşler, etiket ağındaki ağırlığa göre seçildi: sodium-sulfur batteries (başlık+özet ≤ 2018: 495 eser) ve
  magnesium-sulfur batteries (44 eser). A: 3.812 eser (≤ 2018), 9.572 (2019–2025).
- 16 adayın 14'ünde kardeş oranı **0** çıktı → beklenen 0 → metin oranı < 1. Boşluk grubunda tek aday kaldı
  (lithium-ion battery cathodes, beklenen 3,85, gözlenen 2, p = 0,26) — test anlamsız.

## Neden
Kardeş oranı, kardeşlerin küçük metin örnekleminden hesaplanıyordu (ortalama oran; 44 eserlik kardeşin ağırlığı
3.812 eserlik A ile aynı). Küçük taban → oranlar 0'a yapışıyor, gerçek eksiklik ile örneklem gürültüsü ayrılamıyor.

## Düzeltme (veri görülmeden önce sabitlendi, önceden kayıtlı ölçüte girdi)
1. Kardeşler metin büyüklüğüne göre seçilir (en büyük 2, aday 4 tanesinden).
2. Oran havuzlanır: Σ co(S,C) / Σ n(S) (büyük kardeşin ağırlığı büyük).
3. Σ n(S) < 1.000 ise tohum dışlanır ("kardeş tabanı küçük"). Bu kurala göre Li-S tohumu da dışlanır (539 < 1.000).
4. Pilot sonuç dosyası silindi; OpenAlex yanıtları `research/store/` önbelleğinde kalır (yeniden istek yok).

## Yeni hipotez
- H-C1b (E): Kardeş tabanı küçük olan tohumlar için taban, A'nın etiket komşularının (B) metin oranı olabilir
  (`text_check` "ara kavramlar (iyimser)" yolu) — iyimser olduğu için ayrı grup olarak ölçülmeli.
