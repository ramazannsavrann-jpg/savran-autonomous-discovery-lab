"""Ödüllü güvenlik denetim yarışmaları takipçisi (sahibin isteği, 2026-12-01).

Kaynaklar (herkese açık, girişsiz, anahtarsız):
  - Code4rena: https://code4rena.com/api/v1/audits (JSON)
  - Cantina:   https://cantina.xyz/competitions (sayfaya gömülü JSON; yalnız VERİ olarak çözülür, kod çalıştırılmaz)
Çıktı: research/contests/latest.json (+ günlük kopya). Yarışmaya katılım/gönderim bu modülün işi DEĞİL; hesap, kimlik
(KYC), giriş ücreti ve ödeme sahibin kararıdır. Uygunluk puanı sezgiseldir (sınıf E, başarı olasılığı değil):
kalan süre (inceleme zamanı), ödül, gönderilmiş bulgu sayısı (rekabet), giriş ücreti.
"""
from __future__ import annotations

import datetime as dt
import json
import re
from pathlib import Path

C4_URL = "https://code4rena.com/api/v1/audits"
CANTINA_URL = "https://cantina.xyz/competitions"
OUT_DIR = Path("research") / "contests"
UUID_ITEM = re.compile(r'\{\s*"id"\s*:\s*"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"\s*,\s*"name"\s*:')
CLOSED = {"completed", "ended", "finished", "cancelled", "canceled", "escalations_ended", "judging", "reviewing"}
OPEN_CANTINA = {"live", "upcoming", "active"}


def _ts(s: str | None) -> dt.datetime | None:
    if not s:
        return None
    try:
        return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        return None


def _money(s) -> float | None:
    if s is None:
        return None
    m = re.search(r"[\d][\d,]*(?:\.\d+)?", str(s))
    return float(m.group().replace(",", "")) if m else None


def parse_code4rena(data: dict) -> list[dict]:
    x = data.get("data")
    items = x if isinstance(x, list) else next((v for v in (x or {}).values() if isinstance(v, list)), [])
    out = []
    for i in items:
        out.append({"platform": "code4rena", "id": i.get("slug") or i.get("uid"), "name": i.get("title"),
                    "status": str(i.get("status", "")).lower(), "start": i.get("startTime"), "end": i.get("endTime"),
                    "reward_usd": _money(i.get("formattedAmount")), "reward_text": i.get("formattedAmount"),
                    "kind": i.get("auditType"), "code_access": i.get("codeAccess"), "repo": i.get("repo"),
                    "url": f"https://code4rena.com/audits/{i.get('slug')}" if i.get("slug") else None,
                    "findings": None, "entry_fee_usd": 0.0, "kyc": None,
                    "poc_required": i.get("hasMandatoryProofOfConcept")})
    return out


def parse_cantina(html_text: str) -> list[dict]:
    t = html_text.replace('\\"', '"')
    dec, out, seen = json.JSONDecoder(), [], set()
    for m in UUID_ITEM.finditer(t):
        try:
            obj, _ = dec.raw_decode(t, m.start())
        except ValueError:
            continue
        if not isinstance(obj, dict) or obj.get("id") in seen or "totalRewardPot" not in obj:
            continue
        seen.add(obj["id"])
        tf = obj.get("timeframe") or {}
        out.append({"platform": "cantina", "id": obj["id"], "name": obj.get("name"),
                    "status": str(obj.get("status", "")).lower(), "start": tf.get("start"), "end": tf.get("end"),
                    "reward_usd": _money(obj.get("totalRewardPot")),
                    "reward_text": f"{obj.get('totalRewardPot')} {obj.get('currencyCode', '')}".strip(),
                    "kind": obj.get("kind"), "code_access": None, "repo": None, "url": obj.get("url"),
                    "findings": obj.get("totalFindings"), "entry_fee_usd": _money(obj.get("entryFee")) or 0.0,
                    "kyc": obj.get("kycRequired"), "poc_required": None})
    return out


def assess(c: dict, now: dt.datetime) -> dict:
    """Açık mı, kalan gün, uygunluk puanı (sezgisel, E)."""
    start, end = _ts(c.get("start")), _ts(c.get("end"))
    if c["platform"] == "cantina":
        open_now = c["status"] in OPEN_CANTINA and (end is None or end > now)
    else:
        open_now = c["status"] not in CLOSED and (end is None or end > now)
    days_left = round((end - now).total_seconds() / 86400, 1) if end else None
    upcoming = bool(start and start > now)
    score = 0.0
    if open_now and days_left is not None:
        score += min(days_left, 21) / 7                      # inceleme zamanı (≥ 3 hafta en iyi)
        score += min((c.get("reward_usd") or 0) / 100_000, 2)  # ödül
        if c.get("findings"):
            score -= min(c["findings"] / 500, 2)            # çok bulgu = yoğun rekabet / tekrar riski
        if days_left < 3:
            score -= 2                                       # derin inceleme için çok az zaman
        if c.get("code_access") == "top_secret":
            score -= 3                                       # yalnız seçilmiş araştırmacılar
    return {**c, "open": bool(open_now), "upcoming": upcoming, "days_left": days_left, "fit_score": round(score, 2)}


def build(c4: dict | None, cantina_html: str | None, now: dt.datetime | None = None, errors=None) -> dict:
    now = now or dt.datetime.now(dt.timezone.utc)
    items = (parse_code4rena(c4) if c4 else []) + (parse_cantina(cantina_html) if cantina_html else [])
    rows = [assess(c, now) for c in items]
    is_bounty = lambda r: "bounty" in str(r.get("kind", "")).lower()  # noqa: E731
    active = sorted([r for r in rows if r["open"] and not is_bounty(r)], key=lambda r: -r["fit_score"])
    bounties = sorted([r for r in rows if r["open"] and is_bounty(r)], key=lambda r: -(r.get("reward_usd") or 0))
    return {"checked_at": now.isoformat(timespec="seconds"), "evidence_class": "E",
            "note": "Uygunluk puanı sezgiseldir; kazanç olasılığı değildir. Katılım için hesap + KYC + (varsa) giriş ücreti "
                    "sahibin kararıdır. Bulgu yalnız doğrulanmış kanıtla (PoC) ve sahibin onayıyla gönderilir.",
            "sources": {"code4rena": C4_URL, "cantina": CANTINA_URL}, "errors": errors or [],
            "active": active,
            "bounties": bounties,  # süresiz hata ödülü programları; ödül = kritik açık için azami tutar
            "recent_closed": sorted([r for r in rows if not r["open"]],
                                                      key=lambda r: r.get("end") or "", reverse=True)[:10]}


def run(root: Path, client, now: dt.datetime | None = None) -> dict:
    errors, c4, html_text = [], None, None
    try:
        c4 = client.get_json(C4_URL)
    except Exception as e:  # ağ / biçim: diğer kaynak yine işlenir
        errors.append({"source": "code4rena", "error": f"{type(e).__name__}: {e}"[:200]})
    try:
        html_text = client.get(CANTINA_URL).decode("utf-8", "replace")
    except Exception as e:
        errors.append({"source": "cantina", "error": f"{type(e).__name__}: {e}"[:200]})
    out = build(c4, html_text, now, errors)
    d = root / OUT_DIR
    d.mkdir(parents=True, exist_ok=True)
    (d / "latest.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return out
