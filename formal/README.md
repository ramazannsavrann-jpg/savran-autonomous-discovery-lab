# formal/ — Lean 4 ile formal doğrulama

| Dosya | Kanıtlanan | Bağlı olduğu hipotez / deney |
|---|---|---|
| `SHA256EarlyReject.lean` | `h64 = e61` (kaydırma yazmacı) ve erken redin hiçbir geçerli nonce'u atmadığı | H-virtual-chip-001 / `sha256d_rounds` |

- Sürüm `lean-toolchain` ile sabit (çekirdek Lean 4, mathlib yok → hızlı).
- Denetim: `.github/workflows/formal.yml` (her `formal/**` değişikliğinde ve elle). `sorry`, `admit`
  ve yeni `axiom` reddedilir.
- Yerelde: `elan` kurulu ise `cd formal && lean SHA256EarlyReject.lean` (çıktı yoksa ispat geçerli).
