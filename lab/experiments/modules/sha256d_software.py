"""SHA-256d yazılım hız ölçümü (Virtual Chip için yazılım referansı).
Doğruluk: Bitcoin genesis bloğu başlığının hash'i bilinen değerle eşleşmeli.
Etiket: SW — yazılım ölçümü, donanım performansı değildir."""
import hashlib
import struct
import time

GENESIS_HEADER = (
    struct.pack("<I", 1) + bytes(32)
    + bytes.fromhex("4a5e1e4baab89f3a32518a88c31bc87f618f76673e2cc77ab2127b7afdeda33b")[::-1]
    + struct.pack("<III", 1231006505, 0x1D00FFFF, 2083236893))
GENESIS_HASH = "000000000019d6689c085ae165831e934ff763ae46a2a6c172b3f1b60a8ce26f"


def sha256d(b):
    return hashlib.sha256(hashlib.sha256(b).digest()).digest()


def run(params):
    n = int(params.get("hashes", 100_000))
    ok = sha256d(GENESIS_HEADER)[::-1].hex() == GENESIS_HASH
    prefix = GENESIS_HEADER[:76]
    t = time.perf_counter()
    for nonce in range(n):
        sha256d(prefix + nonce.to_bytes(4, "little"))
    naive = time.perf_counter() - t
    # Midstate: ilk 64 bayt sabit → bir kez hesapla, kopyala (ASIC'lerdeki optimizasyonun yazılım karşılığı)
    mid = hashlib.sha256(prefix[:64])
    tail = prefix[64:]
    t = time.perf_counter()
    for nonce in range(n):
        h = mid.copy()
        h.update(tail + nonce.to_bytes(4, "little"))
        hashlib.sha256(h.digest()).digest()
    midstate = time.perf_counter() - t
    # midstate doğruluğu: aynı nonce için aynı sonuç
    h = mid.copy(); h.update(tail + (12345).to_bytes(4, "little"))
    ok = ok and hashlib.sha256(h.digest()).digest() == sha256d(prefix + (12345).to_bytes(4, "little"))
    return {"metrics": {"naive_hashes_per_s": round(n / naive), "midstate_hashes_per_s": round(n / midstate),
                        "midstate_speedup": round(naive / midstate, 3), "label": "SW"},
            "correct": ok, "notes": "genesis hash ve midstate eşdeğerliği kontrol edildi"}
