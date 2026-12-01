"""SHA-256d nonce başına tur sayısı azaltma (Virtual Chip, hipotez H-virtual-chip-001).

Saf Python SHA-256 sıkıştırması ile dört yöntem, aynı nonce aralığında:
  naive      : SHA256(SHA256(başlık)) — 3 sıkıştırma × 64 tur = 192 tur/nonce
  midstate   : ilk 64 bayt sabit → bir kez; 2 × 64 = 128 tur/nonce
  pre3       : midstate + ikinci bloğun ilk 3 turu (W0..W2 nonce'tan bağımsız) ve W16, W17 önceden → 125
  early      : pre3 + erken red. Zorluk ≥ 1 olan her Bitcoin hedefinde geçerli hash'in son kelimesi H7 = 0
               olmak zorundadır (gerekli ön koşul). h64 = e61 olduğundan bu ön koşul 61. turda denetlenir
               (H7 = IV7 + e61 mod 2^32); reddedilen nonce'ta ikinci hash 61 tur → 122 tur/nonce.
               Ön koşulu geçenler için tam 256 bit hedef (bits 0x1d00ffff) ayrıca denetlenir.
Doğruluk: (1) her yöntemin kabul ettiği nonce kümesi naive ile aynı; (2) örnek nonce'larda son hash
hashlib ile bit bit aynı; (3) Bitcoin genesis bloğu (nonce 2083236893) pencere içindeyse bulunur.
Etiket SW: saf Python göreli süre; donanım tasarrufu ayrı hipotezdir (tur sayısı modeli = sınıf C).
"""
import hashlib
import struct
import time

K = [
    0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
    0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
    0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
    0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
    0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
    0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
    0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
    0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2]
IV = [0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a, 0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19]
M = 0xFFFFFFFF
NEED_E61 = (-IV[7]) & M  # H7 = IV7 + h64 = IV7 + e61 = 0  ⇔  e61 = −IV7 mod 2^32

GENESIS_HEADER = (
    struct.pack("<I", 1) + bytes(32)
    + bytes.fromhex("4a5e1e4baab89f3a32518a88c31bc87f618f76673e2cc77ab2127b7afdeda33b")[::-1]
    + struct.pack("<III", 1231006505, 0x1D00FFFF, 2083236893))
GENESIS_NONCE = 2083236893
BITS = 0x1D00FFFF  # genesis zorluğu
TARGET = (BITS & 0xFFFFFF) << (8 * ((BITS >> 24) - 3))  # tam 256 bit hedef


def meets_full_target(state) -> bool:
    """Bitcoin kuralı: gösterilen hash (ters bayt sıralı özet) ≤ hedef. H7 = 0 yalnız gerekli ön koşuldur."""
    return int.from_bytes(struct.pack(">8I", *state)[::-1], "big") <= TARGET


def _rotr(x, n):
    return ((x >> n) | (x << (32 - n))) & M


def schedule(w16, start=16, end=64):
    w = list(w16) + [0] * (64 - len(w16))
    for t in range(start, end):
        s0 = _rotr(w[t - 15], 7) ^ _rotr(w[t - 15], 18) ^ (w[t - 15] >> 3)
        s1 = _rotr(w[t - 2], 17) ^ _rotr(w[t - 2], 19) ^ (w[t - 2] >> 10)
        w[t] = (w[t - 16] + s0 + w[t - 7] + s1) & M
    return w


def rounds(state, w, t0, t1, counter):
    """state = [a..h]; t0..t1-1 turlarını uygular, yeni durum döner. counter[0] tur sayar."""
    a, b, c, d, e, f, g, h = state
    for t in range(t0, t1):
        s1 = _rotr(e, 6) ^ _rotr(e, 11) ^ _rotr(e, 25)
        ch = (e & f) ^ (~e & g)
        t1_ = (h + s1 + ch + K[t] + w[t]) & M
        s0 = _rotr(a, 2) ^ _rotr(a, 13) ^ _rotr(a, 22)
        maj = (a & b) ^ (a & c) ^ (b & c)
        h, g, f, e, d, c, b, a = g, f, e, (d + t1_) & M, c, b, a, (t1_ + s0 + maj) & M
    counter[0] += t1 - t0
    return [a, b, c, d, e, f, g, h]


def compress(iv, block_words, counter):
    st = rounds(list(iv), schedule(block_words), 0, 64, counter)
    return [(x + y) & M for x, y in zip(iv, st)]


def _words(b):
    return list(struct.unpack(">16I", b))


def _second_hash_words(digest_state):
    return list(digest_state) + [0x80000000, 0, 0, 0, 0, 0, 0, 256]


def _block2(prefix76, nonce):
    return _words(prefix76[64:76] + struct.pack("<I", nonce) + b"\x80" + bytes(39) + struct.pack(">Q", 640))


def naive(prefix76, nonce, counter):
    hdr = prefix76 + struct.pack("<I", nonce)
    s = compress(IV, _words(hdr[:64]), counter)
    s = compress(s, _block2(prefix76, nonce), counter)
    return compress(IV, _second_hash_words(s), counter)


def make_midstate(prefix76):
    return compress(IV, _words(prefix76[:64]), [0])


def midstate_hash(mid, prefix76, nonce, counter):
    s = compress(mid, _block2(prefix76, nonce), counter)
    return compress(IV, _second_hash_words(s), counter)


def make_pre3(mid, prefix76):
    """İkinci bloğun nonce'tan bağımsız kısmı: ilk 3 tur sonrası durum, W0..W2 + dolgu, sabit W16 ve W17."""
    w = _block2(prefix76, 0)
    st3 = rounds(list(mid), w, 0, 3, [0])
    w17 = schedule(w, 16, 18)  # W16 = f(W14, W9, W1, W0), W17 = f(W15, W10, W2, W1): nonce (W3) yok
    return st3, w17[:18]


def pre3_hash(mid, pre, nonce, counter, early=False):
    st3, wbase = pre
    w = list(wbase)
    w[3] = struct.unpack(">I", struct.pack("<I", nonce))[0]
    ws = schedule(w, 18, 64)  # W16, W17 önceden hesaplı
    st = rounds(st3, ws, 3, 64, counter)
    s = [(x + y) & M for x, y in zip(mid, st)]
    if early:
        w2 = schedule(_second_hash_words(s), 16, 61)  # 61 tur için W0..W60 yeter
        st61 = rounds(list(IV), w2, 0, 61, counter)
        if st61[4] != NEED_E61:          # e61 ≠ −IV7  ⇒  H7 ≠ 0  ⇒  red
            return None
        w2 = schedule(w2[:61], 61, 64)
        st = rounds(st61, w2, 61, 64, counter)
    else:
        st = rounds(list(IV), schedule(_second_hash_words(s)), 0, 64, counter)
    return [(x + y) & M for x, y in zip(IV, st)]


def run(params):
    n = int(params.get("nonces", 1500))
    start = int(params.get("start", GENESIS_NONCE - 1000))
    prefix = GENESIS_HEADER[:76]
    mid = make_midstate(prefix)
    pre = make_pre3(mid, prefix)
    nonces = range(start, start + n)
    found, full_found, times, round_counts = {}, {}, {}, {}
    methods = {
        "naive": lambda x, c: naive(prefix, x, c),
        "midstate": lambda x, c: midstate_hash(mid, prefix, x, c),
        "pre3": lambda x, c: pre3_hash(mid, pre, x, c),
        "early": lambda x, c: pre3_hash(mid, pre, x, c, early=True),
    }
    for name, fn in methods.items():
        counter = [0]
        hits, full = [], []
        t = time.perf_counter()
        for x in nonces:
            st = fn(x, counter)
            if st is not None and st[7] == 0:      # ön koşul (erken redin denetlediği)
                hits.append(x)
                if meets_full_target(st):          # tam 256 bit hedef
                    full.append(x)
        times[name] = time.perf_counter() - t
        found[name] = hits
        full_found[name] = full
        round_counts[name] = counter[0] / n

    # Doğruluk 1: kabul kümeleri aynı.  2: hashlib ile bit bit aynı (örnekler).  3: genesis bulunur.
    same_sets = all(found[k] == found["naive"] for k in found) and \
        all(full_found[k] == full_found["naive"] for k in full_found)
    ok_hashlib = True
    for x in list(nonces)[:: max(1, n // 25)] + found["naive"]:
        ref = hashlib.sha256(hashlib.sha256(prefix + struct.pack("<I", x)).digest()).digest()
        mine = struct.pack(">8I", *pre3_hash(mid, pre, x, [0]))
        ok_hashlib &= (ref == mine)
    genesis_in = start <= GENESIS_NONCE < start + n
    genesis_ok = (GENESIS_NONCE in full_found["early"]) if genesis_in else True

    base_r, base_t = round_counts["naive"], times["naive"]
    metrics = {f"{k}_rounds_per_nonce": round(v, 3) for k, v in round_counts.items()}
    metrics.update({f"{k}_us_per_nonce": round(times[k] / n * 1e6, 2) for k in times})
    metrics.update({
        "early_round_reduction_vs_naive_pct": round((1 - round_counts["early"] / base_r) * 100, 3),
        "early_round_reduction_vs_midstate_pct": round((1 - round_counts["early"] / round_counts["midstate"]) * 100, 3),
        "early_speedup_vs_naive": round(base_t / times["early"], 3),
        "early_speedup_vs_midstate": round(times["midstate"] / times["early"], 3),
        "h7_zero_hits": len(found["naive"]), "full_target_hits": len(full_found["naive"]),
        "label": "SW-pure-python"})
    return {"metrics": metrics, "correct": same_sets and ok_hashlib and genesis_ok,
            "notes": f"kabul kümeleri aynı={same_sets}, hashlib eşleşmesi={ok_hashlib}, "
                     f"genesis bulundu={genesis_ok if genesis_in else 'pencere dışında'}"}
