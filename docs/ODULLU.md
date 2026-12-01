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
| 107 | 500 $ ispat / 100 $ çürütme | karşı örnek | F (literatür kontrolü) | Mutlu Son; f(7) = 33 doğrulaması açık (SAT, çok zor) |
| 64 | 1000 $ | karşı örnek | F (literatür kontrolü) | Erdős–Gyárfás, min. derece 3; büyük derecede ispatlı |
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

## Literatür kontrolü — ilk iki aday (2026-12-01, web araması; ön baskılar hakemsiz)
- **#64 Erdős–Gyárfás:** tüm graflar 15 düğüme, kübik graflar 29 düğüme kadar doğrulanmış (Royle, Markström);
  karşı örnek en az 17 düğüm, kübikse en az 30 düğüm. 2026'da "minimal karşı örnek ağırlıkla kübiktir" ve "daha
  yapılandırılmış karşı örnek araması" ön baskıları var. 30+ düğümlü kübik grafların sayısı 10¹¹–10¹² düzeyinde →
  ücretsiz Actions'la (iş başına 10 dk) tam tarama **mümkün değil (F)**. Ancak yapılandırılmış alt ailelerde (ör.
  yüksek simetrili / Cayley grafları) hedefli arama E olarak kalır.
- **#107 ES(7) = 33:** hâlâ açık. Aralık 2025 ön baskısı (Dumitru) ~16,7 milyon yan tümceli SAT kodlamasıyla kısmi
  UNSAT sertifikaları üretiyor; tam çözüm büyük hesap ister → sıfır bütçeyle **F**.
- Sonuç: bu iki problem şu an bizim kaynaklarımızla saldırılabilir değil. Bunu ölçmeden önce tespit etmek, boşa
  hesap harcamayı önledi.

## Sıradaki adım
1. Kataloğun geri kalanında "açık görünen ama literatürde çözülmüş" problemleri bulmak (OpenAlex araması; ucuz).
2. OEIS bağlantılı açık problemlerde dizinin yeni terimlerini hesaplamak (küçük hesap, doğrulanabilir, yayınlanabilir).
3. Ağır hesap gerektiren adaylar için (#64 alt aileleri, #107) yalnız sahibin onayıyla sunucu — bütçe sıfır kuralı
   değişmedikçe yapılmaz.

## Denetim yarışmaları takipçisi (2026-12-01, sahibin onayı)
`python -m lab contests` (her gün `daily-research` içinde) → `research/contests/latest.json`; panelde Keşif → Ödüllü.
Kaynaklar herkese açık ve girişsiz: Code4rena yarışma API'si, Cantina yarışma sayfası. Süreli yarışmalar ile süresiz hata
ödülü programları ayrı listelenir. Uygunluk puanı (E): kalan süre, ödül, gönderilmiş bulgu sayısı, giriş ücreti.
İlk kontrol: tek açık yarışma Morpho Midnight Adapter (400.000 $, 1,5 gün, 707 bulgu, 30 $ ücret, KYC) — katılmama
kararı: süre çok kısa, kod çok iyi denetlenmiş (F). Code4rena'da Nisan 2026'dan beri yeni yarışma yok.
Katılım: sahip hesap + KYC açtıktan sonra; bulgu yalnız doğrulanmış PoC ile ve sahibin onayıyla gönderilir.
