# Analiz — H-C1 sonucu: kardeş tabanlı metin boşluğu geleceği öngörmüyor (2026-12-28)

Hipotez: `research/hypotheses/future-technologies/H-future-technologies-002-*.yaml` (önceden kayıtlı 2026-12-14).
Veri: `research/gaps/textbacktest-2018-all.json` (18 tohum, `gap-text` workflow'u 2026-12-15 → 12-28, ~1.200 OpenAlex
araması, 429 yok). Ek analiz: `research/gaps/textbacktest-2018-null.json` (`python -m lab gaps --text-null`).
Kanıt sınıfı: **B** (gerçek veriyle ölçüm). Karar: **desteklenmedi (rejected).**

## Önceden kayıtlı ölçüt ve sonuç
- Kural: ≥ 8 kullanılabilir tohum, tohum düzeyi işaret-çevirme testi, ort(gap − matched) ln büyüme > 0 ve **p < 0,01**.
- 18 tohumun 9'u dışlandı (5 tanesi kardeş tabanı < 1.000 eser, 3 tanesi kesimde < 300 metin eseri, ör. LLM, GNN,
  federated learning — 2018'de henüz küçük alanlar). **9 kullanılabilir tohum** → ölçüt uygulanabilir.
- Birincil: ortalama fark **+0,566**, **p = 0,090** → eşik sağlanmadı. "Öngörü" denmez.

| Tohum | gap çifti | fark (gap − matched) |
|---|---|---|
| post-quantum cryptography | 5 | +2,590 |
| spiking neural networks | 1 | +1,979 |
| reinforcement learning | 5 | +1,229 |
| protein folding | 2 | +0,498 |
| solid-state batteries | 4 | +0,229 |
| perovskite solar cells | 4 | +0,023 |
| combinatorial optimization | 5 | +0,012 |
| automated theorem proving | 5 | −0,361 |
| homomorphic encryption | 1 | −1,102 |

- Tek tohum çıkarma: p 0,035–0,180 arası; hiçbir durumda < 0,01 değil. Ortalamayı iki tohum (PQC, SNN) taşıyor.
- İkincil (bilgi): çift düzeyinde p = 0,0087 — ama çiftler aynı tohum içinde bağımsız değil (aynı A, aynı kardeş
  tabanı), bu yüzden birincil test tohum düzeyinde seçilmişti. Rastgele gruba göre: +0,30, p = 0,135.

## Yeni bulgu: eşleştirilmiş taban kendisi yanlı (sınıf B, önceden kayıtlı değil)
Eşleştirilmiş grubun ortalaması **−0,434** (rastgele +0,028). Sebep: matched adaylar yalnız metin oranı < 1,5 olanlardan,
yani kesim öncesi kardeşlere göre **fazla** görünenlerden seçiliyor; sayım gürültüsü nedeniyle bunlar sonra aşağı
yönlü ortalamaya döner. Boşluk grubu tersine (az görünen) seçildiği için yukarı döner. Ölçüm:

| Sıfır modeli (H0: boşluğa bağlı değişim yok) | sıfır ortalaması | %95 üst | gözlenen | p |
|---|---|---|---|---|
| Saf Poisson gürültüsü + aynı seçim kuralı | 0,195 | 0,408 | 0,566 | 0,005 |
| + çifte özgü rastgele eğilim, σ = 0,80 (gözlenen satır varyansı 0,73 / Poisson 0,24'e kalibre) | 0,192 | 0,592 | 0,566 | 0,061 |

- Seçim kuralı tek başına **~0,19** fark üretiyor: ham farkın üçte biri yapaylık.
- Gerçek veride ln büyüme varyansı Poisson'un **3 katı** (alanların kendi eğilimleri). Bunu hesaba katan kalibre
  modelde kalan +0,37 fark anlamlı değil (p = 0,061), önceden kayıtlı testle tutarlı.
- Saf Poisson modelinin p = 0,005'i yanıltıcıdır (aşırı dağılımı yok sayıyor); bu yüzden kullanılmaz.
- Doğrulama: `select_groups` kayıtlı 9 tohumun gap/matched gruplarını birebir üretti (0 uyumsuzluk); sıfır modeli
  yapay veride gerçek etkiyi ayırıyor, etkisiz veride ayırmıyor (`tests/test_gaps_text.py`).

## Neden başarısız oldu / ne öğrendik
1. **Örneklem küçük:** 18 tohumun yarısı kardeş tabanı ya da 2018 büyüklüğü yüzünden düştü. Kardeş = "aynı baş isim"
   kuralı (… batteries, … solar cells) bilgisayar bilimi alanlarında çoğu zaman kardeş bulamıyor.
2. **Taban tasarımı:** "aynı başlangıç sayısı ama eksik değil" tabanı ortalamaya dönüşü ayırmak için konmuştu, ama
   seçim koşulu (oran < 1,5) ters yönlü ortalamaya dönüş yarattı. 12-01 etiket testinde de eşleştirilmiş grup −0,32 idi:
   aynı yanlılık o testte de büyük olasılıkla vardı.
3. Sinyalin yönü tutarlı (3 bağımsız ölçümde de boşluk > taban: etiket testi, metin testi, rastgeleye göre), ama hiçbiri
   önceden belirlenen eşiğe ulaşmadı. Bu "etki yok" kanıtı değil; **küçük etki + yetersiz güç** ile uyumlu.

## Sonraki hipotez adayları (E, test edilmedi)
- **H-C2:** taban seçimini sıfır modeline taşımak — her çifte, kendi kesim öncesi sayısı ve kardeş beklentisinden
  türetilen *beklenen ortalamaya dönüş* çıkarılır (Poisson-gamma büzülme / empirical Bayes), sonra boşluk grubu
  rastgele ve tüm havuzla karşılaştırılır. Kayıtlı veriyle ağsız yapılabilir, ama aynı veri görüldüğü için yalnız
  yeni tohumlarla (ör. kesim 2015, yeni 18 tohum) önceden kayıtlı test edilebilir.
- Kardeş kuralını genişletmek (ortak ara kavram tabanı, H-C1b) kullanılabilir tohum sayısını artırır; güç analizi:
  yapaylıktan arınmış etki +0,37, tohum farklarının sd'si 1,17 → tek yönlü α = 0,01, güç %80 için
  n ≈ ((2,33 + 0,84)·1,17 / 0,37)² ≈ **100 kullanılabilir tohum** (yarısı dışlandığına göre ~200 tohum, günde 2 tohumla
  ~100 gün). Ham etki (+0,57) gerçek olsaydı bile ~43 tohum gerekirdi.
- Karar: güç gereksinimi yüksek, beklenen kazanç düşük. Boşluk motoru "araştırma sorusu üreticisi" (E) olarak kalır;
  bu yönde yeni veri toplama şimdilik **ertelenir**.
