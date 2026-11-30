/-!
# SHA-256 erken red kuralının formal doğrulaması

Hipotez: `research/hypotheses/virtual-chip/H-virtual-chip-001-*.yaml`
Deney:   `lab/experiments/modules/sha256d_rounds.py`

Bu dosya, deneyde kullanılan erken red kuralının iki dayanağını kanıtlar:

1. SHA-256 turu bir kaydırma yazmacıdır: `h(t+3) = e(t)`. Dolayısıyla 64 turluk bir
   sıkıştırmada son `h`, 61. tur sonundaki `e`'dir (`h64_eq_e61`). Kanıt tur içindeki
   karmaşık fonksiyonlardan (Σ, Ch, Maj, K, W) bağımsızdır: tur, onların ürettiği iki ara
   değer `t1`, `t2` ile soyutlanır.
2. 32 bit aritmetikte `H7 = (IV7 + h64) mod 2^32 = 0` ancak ve ancak `h64 = 2753508071`
   (= 2^32 − 0x5be0cd19). Bu nedenle `e61 ≠ 2753508071` ise nonce güvenle reddedilir:
   geçerli bir nonce asla atılmaz (`no_false_reject`).

Yalnız çekirdek Lean 4 kullanılır (mathlib yok).
-/

namespace Savran.SHA256

/-- SHA-256 tur durumu (a..h). Kelime türü soyut tutulur. -/
structure State (α : Type) where
  a : α
  b : α
  c : α
  d : α
  e : α
  f : α
  g : α
  h : α

/-- Bir SHA-256 turu. `t1 = h + Σ1(e) + Ch(e,f,g) + K + W`, `t2 = Σ0(a) + Maj(a,b,c)`. -/
def round {α : Type} [Add α] (s : State α) (t1 t2 : α) : State α :=
  { a := t1 + t2, b := s.a, c := s.b, d := s.c, e := s.d + t1, f := s.e, g := s.f, h := s.g }

/-- Bir tur dizisini uygular. Her eleman o turun `(t1, t2)` değeridir. -/
def run {α : Type} [Add α] (s : State α) (l : List (α × α)) : State α :=
  l.foldl (fun st p => round st p.1 p.2) s

/-- Kaydırma yazmacı: üç tur sonra `h`, başlangıçtaki `e`'dir. -/
theorem h_after_three {α : Type} [Add α] (s : State α) (x1 y1 x2 y2 x3 y3 : α) :
    (round (round (round s x1 y1) x2 y2) x3 y3).h = s.e := rfl

theorem run_append {α : Type} [Add α] (s : State α) (l₁ l₂ : List (α × α)) :
    run s (l₁ ++ l₂) = run (run s l₁) l₂ := by
  simp [run, List.foldl_append]

theorem h_three_more {α : Type} [Add α] (s : State α) (l : List (α × α)) (hl : l.length = 3) :
    (run s l).h = s.e := by
  match l, hl with
  | [_, _, _], _ => rfl

/-- `h64 = e61`: 64 turluk sıkıştırmada son `h`, ilk 61 turdan sonraki `e`'dir. -/
theorem h64_eq_e61 {α : Type} [Add α] (s : State α) (l : List (α × α)) (hl : l.length = 64) :
    (run s l).h = (run s (l.take 61)).e := by
  have hsplit : l = l.take 61 ++ l.drop 61 := (List.take_append_drop 61 l).symm
  have hdrop : (l.drop 61).length = 3 := by simp [hl]
  calc (run s l).h = (run s (l.take 61 ++ l.drop 61)).h := by rw [← hsplit]
    _ = (run (run s (l.take 61)) (l.drop 61)).h := by rw [run_append]
    _ = (run s (l.take 61)).e := h_three_more _ _ hdrop

/-- SHA-256 başlangıç değeri IV7 = 0x5be0cd19. -/
def IV7 : Nat := 1541459225

/-- Erken red eşiği: 2^32 − IV7 = 0xa41f32e7. Python'daki `NEED_E61` ile aynı (test ediliyor). -/
def NEED : Nat := 2753508071

theorem need_def : NEED = 4294967296 - IV7 := by decide

/-- 32 bit kelimelerde: `(IV7 + h) mod 2^32 = 0 ↔ h = NEED`. -/
theorem early_reject_iff (h : Nat) (hh : h < 4294967296) :
    (IV7 + h) % 4294967296 = 0 ↔ h = NEED := by
  unfold IV7 NEED
  omega

/-- Erken red güvenlidir: son kelimesi sıfır olan (geçerli) bir sonuçta `e61 = NEED` olur;
dolayısıyla `e61 ≠ NEED` koşuluyla reddedilen hiçbir nonce geçerli değildir.
`State Nat` üzerinde 32 bit kelimeler, `e61 < 2^32` varsayımıyla modellenir. -/
theorem no_false_reject (s : State Nat) (l : List (Nat × Nat)) (hl : l.length = 64)
    (hlt : (run s (l.take 61)).e < 4294967296)
    (hvalid : (IV7 + (run s l).h) % 4294967296 = 0) :
    (run s (l.take 61)).e = NEED := by
  rw [h64_eq_e61 s l hl] at hvalid
  exact (early_reject_iff _ hlt).mp hvalid

end Savran.SHA256
