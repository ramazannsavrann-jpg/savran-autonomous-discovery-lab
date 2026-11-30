-- Bilerek YANLIŞ: denetimin hatayı yakaladığını göstermek için (geri alınacak)
theorem yanlis (h : Nat) (hh : h < 4294967296) : (1541459225 + h) % 4294967296 = 0 ↔ h = 0 := by
  omega
