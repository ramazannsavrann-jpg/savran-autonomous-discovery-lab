import hashlib
import struct

from lab.config import load  # noqa: F401
from lab.experiments import runner
from lab.experiments.modules import sha256d_rounds as s

PREFIX = s.GENESIS_HEADER[:76]


def test_pure_python_compression_matches_hashlib():
    for n in (0, 1, 2**31, s.GENESIS_NONCE):
        ref = hashlib.sha256(hashlib.sha256(PREFIX + struct.pack("<I", n)).digest()).digest()
        assert struct.pack(">8I", *s.naive(PREFIX, n, [0])) == ref


def test_all_methods_agree_and_count_rounds():
    mid = s.make_midstate(PREFIX)
    pre = s.make_pre3(mid, PREFIX)
    for n in (5, 77, s.GENESIS_NONCE):
        a = s.naive(PREFIX, n, [0])
        assert s.midstate_hash(mid, PREFIX, n, [0]) == a
        assert s.pre3_hash(mid, pre, n, [0]) == a
    c = [0]
    s.naive(PREFIX, 5, c)
    assert c[0] == 192
    c = [0]
    s.pre3_hash(mid, pre, 5, c)
    assert c[0] == 125
    c = [0]
    assert s.pre3_hash(mid, pre, 5, c, early=True) is None and c[0] == 122  # reddedildi, 61. turda


def test_early_reject_keeps_genesis():
    mid = s.make_midstate(PREFIX)
    pre = s.make_pre3(mid, PREFIX)
    c = [0]
    st = s.pre3_hash(mid, pre, s.GENESIS_NONCE, c, early=True)
    assert st is not None and st[7] == 0 and c[0] == 125  # kabul edilen nonce tam hesaplanır
    digest = struct.pack(">8I", *st)[::-1].hex()
    assert digest == "000000000019d6689c085ae165831e934ff763ae46a2a6c172b3f1b60a8ce26f"


def test_e61_identity():
    # SHA-256 kaydırma yapısı: h(t+3) = e(t) → h64 = e61
    mid = s.make_midstate(PREFIX)
    pre = s.make_pre3(mid, PREFIX)
    st3, wbase = pre
    w = list(wbase)
    w[3] = 123456
    st = s.rounds(st3, s.schedule(w, 18, 64), 3, 64, [0])
    w2 = s.schedule(s._second_hash_words([(x + y) & s.M for x, y in zip(mid, st)]))
    e61 = s.rounds(list(s.IV), w2, 0, 61, [0])[4]
    h64 = s.rounds(list(s.IV), w2, 0, 64, [0])[7]
    assert e61 == h64


def test_run_small_window_correct():
    r = s.run({"nonces": 60, "start": s.GENESIS_NONCE - 30})
    m = r["metrics"]
    assert r["correct"] and m["h7_zero_hits"] == 1 and m["full_target_hits"] == 1
    assert m["naive_rounds_per_nonce"] == 192 and m["midstate_rounds_per_nonce"] == 128
    assert m["pre3_rounds_per_nonce"] == 125 and 122 < m["early_rounds_per_nonce"] < 122.1
    assert abs(m["early_round_reduction_vs_naive_pct"] - 36.4) < 0.2


def test_runner_executes_allowlisted_module(lab):
    rec = runner.run(lab, "sha256d_rounds", {"nonces": 40, "start": s.GENESIS_NONCE - 20})
    assert rec["status"] == "ok", rec.get("error")
    assert rec["project"] == "virtual-chip"


def test_python_constant_matches_lean_proof():
    # formal/SHA256EarlyReject.lean: NEED = 2753508071 = 2^32 − IV7 (Lean'de kanıtlandı)
    from conftest import ROOT
    lean = (ROOT / "formal" / "SHA256EarlyReject.lean").read_text(encoding="utf-8")
    assert "def NEED : Nat := 2753508071" in lean and "def IV7 : Nat := 1541459225" in lean
    assert s.NEED_E61 == 2753508071 and s.IV[7] == 1541459225


def test_h7_zero_is_only_a_precondition():
    # Son kelimesi 0 ama üst kelimeleri büyük bir durum: ön koşulu geçer, tam hedefi geçmez.
    st = [0xFFFFFFFF] * 7 + [0]
    assert st[7] == 0 and not s.meets_full_target(st)
    assert s.TARGET == 0x00FFFF * 2 ** (8 * (0x1D - 3))
