# Analiz — formül avı, Ramanujan Machine dışı uzaylar (HANDOFF B, 2026-12-01)

Deneyler: `EXP-20261201-182945` (zeta5_mixed), `-183130` (zeta5_wide), `-183245` (zeta3_symmetric),
`-183252` (shifted_extended). Literatür işaretleri: `research/conjectures/<id>.json`.

## Ne yapıldı
- Yeni sabitler (`constants: extended`, 32 sabit): ζ(5) (Borwein alterne seri), Γ(1/4) (AGM), Gauss sabiti G,
  lemniskat ϖ = πG, Γ(1/4)²/π, Γ(1/4)⁴/π², ζ(5)/π⁴, ζ(5)/ζ(3), π·ln2, ln2/π, ln²2, π√2, π√3, π³, ζ(3)/π², ζ(3)/π³,
  G_catalan/π, eπ, e/π, ln(1+√2), √π. Hepsi 20 basamaklık bilinen değerlerle doğrulandı.
- Yeni uzaylar: `shifted` b(n) = s·nᵏ·(c·n+t)ᵐ; `symmetric` a(n) = (2n+1)·Q(n(n+1)), b(n) = s·nᵖ.
- **Karma eşleşme** (iki sabitli, LLL): 1/v ya da v'nin {1, K1, K2} ile rasyonel doğrusal ilişkisi.
- **Eşdeğerlik indirgemesi**: c(n) = p·n + r dönüşümü geri alınır (18 "bilinmeyen" → 3'e düştü).
- **Otomatik literatür kontrolü**: H. Cohen, *Continued Fractions of Polynomial Type: Theory and Encyclopedic
  Dictionary* (arXiv:2607.06581v2, 2026) sözlüğünden 1669 girdi (sabitler + işlevler; değişkenler ızgarayla
  örneklenir, ~27 bin kuyruk) çıkarıldı → `research/literature/cohen-2026-pcf-index.json`. Kuyruk eşleşmesi
  (kaydırma, işaret, ölçek, eşdeğerlik sonrası) = "bilinen".

## Sonuçlar (kanıt sınıfıyla)
| Profil | Taranan | ≥30 basamak | Sözlükte | Bilinmeyen | Kontrol |
|---|---|---|---|---|---|
| zeta5_mixed | 115.248 | 1 | 1 | 0 | RM ζ(5) formülü yeniden bulundu ✓ |
| zeta5_wide | 1.786.080 | 0 | 0 | 0 | — (kontrol yok) |
| zeta3_symmetric | 159.720 | 3 | 3 | 0 | Apéry yeniden bulundu ✓ |
| shifted_extended | 681.984 | 97 | 84 | 2 | 4/π ✓ |

- **ζ(5): yeni formül yok (B — gerçek deneyle ölçülmüş olumsuz sonuç).** Taranan uzayda (a = (2n+1)Q(n(n+1)),
  deg Q = 2, b = s·n¹⁰) tek eşleşme Ramanujan Machine'in bilinen
  a(n) = (2n+1)(n⁴+2n³+19n²+18n+13), b(n) = −n¹⁰ → 64/v = 64ζ(5) + 176ζ(3) − 273 formülü (Cohen sözlüğünde
  "4ζ(5)+11ζ(3)" girdisi). Saf ζ(5) Möbius eşleşmesi 1,9 milyon kesirde **sıfır**.
- **ζ(3)**: 3 formül (Apéry 6/ζ(3), 8/(7ζ(3)), 12/(7ζ(3))) — üçü de sözlükte, bilinen.
- **Γ(1/4) / Gauss / lemniskat**: a = 4n+3, b = −n(2n+1) → 2G/(2G−1) sözlükte (Γ(3/4)²/√(2π) girdisi), bilinen.
  a = 2n+5, b = 3n² → 3/(6 − π√3): sözlükte (π/√3 ailesi), bilinen.
- **Lemniskat adayı bilinen çıktı:** a(n) = 4n + 5, b(n) = −n(2n+3) → 6/(4 − ϖ) ilk taramada "sözlükte yok"
  görünüyordu; ızgara genişletilince Cohen'in c·₂F₁(a, a−½; c; z)/₂F₁(a, a+½; c+1; z) ailesinin z = ½,
  (a, c) = (½, 5/4) özel hali olarak tanındı (3 değişkenli girdilerde ızgara artık tam).
- **2 bilinmeyen aday (sınıf C: 70 basamak sayısal eşleşme; yenilik sınıf E: sözlükte yok ≠ yeni):**
  1. a(n) = n² + 4n + 3, b(n) = −n²(n+3) → 3e/(2e − 2)
  2. a(n) = n² + 4n + 5, b(n) = 2n(n+2)² → 1 − e²
  Değerlendirme (D): ikisi de e'nin ₁F₁ ailesine çok yakın (aynı uzaydaki 4 komşusu sözlükte ₁F₁(a;b;z) olarak
  eşleşti; geniş ₁F₁/₂F₁ ızgarasında da eşleşmedi) — büyük olasılıkla bir Bauer–Muir dönüşümü. Yeni matematik
  iddiası **yapılmaz**.

## Başarısızlıklar ve kör noktalar (öğrenilen)
1. **İlk sürüm karma sabitleri göremiyordu**: RM ζ(5) formülü uzayda vardı ama tek sabitli Möbius eşleştirici
   bulamadı. Literatür araması bunu ortaya çıkardı → LLL karma eşleştirici eklendi, formül kontrol olarak zorunlu.
2. **Yanıltıcı yakınsama**: aynı formül kayan noktada 20 terimde 1e-14'e iniyor, ama tam aritmetikte
   d=300'de yalnız ~29 basamak (polinom kuyruk, ~d⁻¹⁰). hp_depth 600 ile doğrulama başarısızdı → 2400.
3. **Yavaş yakınsayan kesirler taranmaz**: Ramanujan'ın Γ(1/4) kesri (a = 4, b = (2n−1)²) |v(d) − v(d/2)| < 1e-9
   süzgecine takılır. Bu bilinen kör nokta; Γ kesirlerinin çoğu bu sınıfta.
4. **Sezgisel "bilinmeyen" etiketi abartılı**: 18 "bilinmeyen" formülün 15'i eşdeğerlik dönüşümü ya da ₁F₁ özel hali.

## Yeni hipotezler (E)
- H-B1: Yavaş yakınsayan kesirler için Richardson / Bauer–Muir hızlandırma eklenirse Γ(1/4), Γ(1/3) uzayları
  taranabilir (Cohen kitabı bölüm 4: Bauer–Muir–Apéry hızlandırma).
- H-B2: Karma eşleşmeyi {1, ζ(3), ζ(5), π², π⁴} 5'li tabana genişletmek (LLL boyutu 6) ζ(5) için RM'nin
  "zeta-orders" ailesinin dışında kalan ilişkileri arar.
- H-B3: deg Q = 3 (a derecesi 7, b = s·n¹⁴) ζ(7) uzayı — ölçülmedi.

## Sonuç güncellemesi (2026-12-07, haftalık otonom oturum) — 2 aday ispatlandı, yeni değil

`lab/pcf_proof.py` (Euler tipi indirgeme) artık `python -m lab conjectures check` içinde her formüle `proof` alanı yazıyor.
Kayıtlı 102 benzersiz formülün sonucu (gerçek çalıştırma, ~80 sn): 56 ispatlandı (47 exp ailesi + 9 rasyonel seri → ζ/polilog),
3 "kesir = seri ispatlı, kapalı form yok" (√3), 2 "faktöriyel çözüm doğrulanamadı", 41 "faktöriyel çözüm yok" (Apéry tipi
ζ(3) kesirleri dahil — Euler tipi olmadıkları beklenen sonuç).

- **Aday 1** a = n²+4n+3, b = −n²(n+3): 2p_n − 3q_n = (n+3)((n+1)!)² → v = 3e/(2e−2). **A (ispatlı), yenilik yok** (Euler tipi).
- **Aday 2** a = n²+4n+5, b = 2n(n+2)²: v = **e² − 1** (yukarıdaki "1 − e²" yazımı hatalıydı: kayıttaki ifade
  (1 − e²)/(−1); sürekli kesir 60 terimde 6,389056… veriyor). **A (ispatlı), yenilik yok** (Euler tipi).
- **RM ζ(5) formülü** (64/v = 64ζ(5)+176ζ(3)−273) artık "ispatlandı": kapalı form kısmi kesirlerle sembolik; doğrudan seri
  400 terimde ancak ~31 basamak güvenilir (terimler ~n⁻¹³) → eşik güvenilir basamağa indirildi ve ayrıca mpmath `nsum`
  (Richardson/Euler–Maclaurin) ile bağımsız toplam 68 basamak tuttu. Bilinen formül (Ramanujan Machine) — yeni değil.

Bulunan hata (negatif testle): `verify_solution_symbolic` yalnız rekürans özdeşliğini denetliyordu; β bozulsa da "doğrulandı"
diyordu (biçim her α, β için reküransı sağlar). Başlangıç koşulları D₀, D₁ = α·p + β·q tam aritmetikle eklendi. Kayıtlı
sonuçlar değişmedi (bulucu zaten başlangıç koşullarını sağlayan çözüm üretiyordu), ama denetim artık bağımsız.

Sonuç: formül avının bugüne kadarki bütün "sözlükte yok" adayları ya eşdeğerlik dönüşümü ya da ispatlı Euler tipi.
**Açık aday: 0.** Ders: "sözlükte yok" süzgecinden sonra Euler tipi ispat süzgeci zorunlu — artık otomatik.
