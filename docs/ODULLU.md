# Ödüllü araştırma problemleri — yeni alan (sahibin isteği, 2026-12-01)

Amaç: ödüllü matematik/araştırma problemlerinde **hesapla ilerletilebilir** olanları bulmak, laboratuvarın
araçlarıyla saldırmak ve doğrulanmış sonuç çıkarsa ödül/yayın yoluna gitmek. Hiçbir sonuç uzman doğrulaması ve
yayın olmadan "çözüldü" diye sunulmaz. Bütçe sıfır kuralı geçerli.

## Dürüst beklenti
- Milenyum problemleri (1 M$) ve ünlü varsayımlar: **sınıf F** — ispat ister, hesap çözmez.
- Erdős problemleri: açık ve ödüllü 52 problem, toplam ~33.000 $ (`python -m lab prizes`, kaynak: Tao'nun Apache-2.0
  veritabanı). Çoğu asimptotik ispat ister. Hesapla saldırılabilir olanlar az ve **rekabet yüksek**: veritabanında
  "AI attempts" sütunu var, birçok yapay zekâ ekibi bu listeyi tarıyor.
- En olası kazanç: küçük durum sonuçları, OEIS dizisi terimleri, sınır iyileştirmeleri (yayınlanabilir, çoğu ödülsüz);
  nadiren küçük ödül. Sınıf E.

## İlk katalog (2026-12-01, `research/prizes/erdos-catalog.json`)
Elle okunan, hesapla saldırılabilir 6 ödüllü problem:

| # | Ödül | Tür | Bizim şansımız | Not |
|---|---|---|---|---|
| 107 | 500 $ ispat / 100 $ çürütme | karşı örnek | E | Mutlu Son; f(7) = 33 doğrulaması açık (SAT, çok zor) |
| 64 | 1000 $ | karşı örnek | E | Erdős–Gyárfás, min. derece 3; büyük derecede ispatlı |
| 128 | 250 $ | karşı örnek | E | Üçgen yoğunluğu; Razborov flag cebiri sınırı |
| 7 | 25 $ (Selfridge: açık örnek 2000 $) | açık örnek | E | Tek modüllü örtü sistemi; ekok 9 ya da 15'e bölünür |
| 114 | 250 $ | karşı örnek | F | Tao 2025 büyük n'yi çözdü |
| 19 | 500 $ | sonlu karar | F | Büyük n ispatlı, kalan aralık hesapla bitmez |

## Saldırı yöntemleri (kurulacak yapı)
1. **Literatür kontrolü** (var): OpenAlex + PCF sözlüğü yaklaşımı → "açık görünen ama çözülmüş" problemleri bulmak.
2. **Karşı örnek / konstrüksiyon araması** (Mekanizma 3, kurulacak): SAT çözücü (ör. CaDiCaL, açık kaynak) +
   evrimsel yerel arama; graf/küme/nokta kümesi temsilleri; kesin doğrulayıcı. Hesap sınırı: Actions'ta iş başına 10 dk
   → yalnız küçük durumlar; ağır iş için sahibin onayıyla sunucu (bütçe sıfır kuralı nedeniyle şimdilik yok).
3. **Formal doğrulama** (var): sonlu sonuçlar Lean 4'te (`decide`/sertifika) denetlenir.
4. **OEIS katkısı**: açık problemlere bağlı dizilere yeni terim hesaplamak (ödülsüz, ölçülebilir, yayınlanabilir).

## Diğer ödüllü kaynaklar (bilgi; bu oturumda doğrulanmadı, sınıf E)
Hutter Prize (veri sıkıştırma), Kaggle yarışmaları (makine öğrenmesi; hesap gerektirir), EFF büyük asal ödülleri
(dev hesap gerekir), Beal varsayımı (1 M$, ispat ister). Her biri katalog eklenmeden önce resmî sayfasından
doğrulanacak.

## Sıradaki adım
Mekanizma 3 için ilk hedef: #64 (min. derece 3, 2^k döngüsüz graf araması) ya da #107'nin küçük durumları —
önce literatürde hangi boyutlara kadar tarandığı kontrol edilecek (aynı aramayı tekrarlamamak için).
