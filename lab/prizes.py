"""Ödüllü araştırma problemleri kataloğu (yeni alan, sahibin isteği 2026-12-01).

İlk kaynak: Erdős problem veritabanı (T. Tao ve katkıcılar, github.com/teorth/erdosproblems, Apache-2.0;
problem metinleri erdosproblems.com, T. F. Bloom). `data/problems.yaml` yalnız VERİ olarak okunur (yaml.safe_load),
hiçbir kod çalıştırılmaz.

Amaç: her ödüllü ve açık problemi bu laboratuvarın araçlarıyla saldırılabilirliğine göre sıralamak. Puan sezgiseldir
(kanıt sınıfı E): durum türü (karşı örnekle çürütülebilir / sonlu hesapla karar verilebilir), konu etiketi ve OEIS
dizisi bağlantısı. Elle okunan problemlerin notları `NOTES` içindedir (kaynak sayfa tarihiyle).
Bir problemin ödülü ancak uzman doğrulaması + yayınla kazanılır; bu modül hiçbir başarı iddia etmez.
"""
from __future__ import annotations

import datetime as dt
import json
import re
from pathlib import Path

import yaml

SOURCE_URL = "https://raw.githubusercontent.com/teorth/erdosproblems/main/data/problems.yaml"
SOURCE = "Erdős problem database (github.com/teorth/erdosproblems, Apache-2.0); erdosproblems.com"
OUT_DIR = Path("research") / "prizes"

OPEN_STATES = ("open", "falsifiable", "verifiable", "decidable")
# Durum türü → hesapla saldırılabilirlik ağırlığı (sezgisel)
STATE_WEIGHT = {"falsifiable": 3.0, "verifiable": 3.0, "decidable": 2.0, "open": 1.0}
# Bilgisayar aramasına daha yatkın konular (konstrüksiyon / küçük durum / sonlu yapı)
COMPUTATIONAL_TAGS = {"ramsey theory": 1.0, "sidon sets": 1.0, "graph theory": 0.5, "geometry": 0.5,
                      "distances": 0.5, "covering systems": 1.0, "additive basis": 0.5, "turan number": 0.5,
                      "hypergraphs": 0.3, "chromatic number": 0.5, "iterated functions": 0.5, "divisors": 0.5}

# Elle okunan problemler (erdosproblems.com, 2026-12-01). Kanıt sınıfı: bizim saldırı şansımız için D/E/F.
NOTES = {
    "7": {"class": "E", "note": "Tek modüllü örtü sistemi: açık örnek için Selfridge 2000 $ (Erdős yokluk ispatına 25 $). "
                                 "Örneğin varsa ekok'u 9 ya da 15'e bölünür (BBMST22). Çok taranmış arama alanı."},
    "19": {"class": "F", "note": "Erdős–Faber–Lovász: büyük n için ispatlandı (KKKMO21), n < 10 Hindman. Kalan sonlu aralık "
                                  "hesapla bitirilemeyecek kadar büyük."},
    "64": {"class": "E", "note": "Erdős–Gyárfás: büyük min. derecede doğru (Liu–Montgomery). Min. derece 3 için karşı örnek "
                                  "araması (2^k uzunluklu döngüsüz graf) yapılabilir; birçok aile için doğrulanmış."},
    "107": {"class": "E", "note": "Mutlu Son (Happy Ending): 500 $ ispat, 100 $ çürütme. f(6) = 17 bilgisayarla (2006); "
                                   "f(7) = 33 doğrulaması açık, ödülsüz ama yayınlanabilir; SAT ile çok zor."},
    "114": {"class": "F", "note": "Lemniskat uzunluğu: Tao (2025) büyük n için çözdü; küçük n için sayısal karşı örnek "
                                   "araması mümkün ama z^n − 1'in yerel maksimum olduğu biliniyor (FrNa09)."},
    "128": {"class": "E", "note": "Erdős–Rousseau üçgen yoğunluğu (sabit 50): Razborov 27/1024'e kadar ispatladı; küçük "
                                   "graflarda karşı örnek araması mümkün, flag cebiri ile yarışılır."},
}


def _amount(prize: str | None) -> int:
    m = re.search(r"[\d,]+", prize or "")
    return int(m.group().replace(",", "")) if m and "$" in (prize or "") else 0


def _oeis(p: dict) -> list[str]:
    return [x for x in (p.get("oeis") or []) if isinstance(x, str) and x.startswith("A")]


def score(p: dict) -> float:
    state = str((p.get("status") or {}).get("state", "")).split(" ")[0]
    s = STATE_WEIGHT.get(state, 0.0)
    s += max((COMPUTATIONAL_TAGS.get(t, 0.0) for t in p.get("tags") or []), default=0.0)
    s += 0.5 if _oeis(p) else 0.0           # hesaplanabilir dizi var: küçük durumlar ölçülebilir
    s -= 0.1 * min(int((p.get("forum") or {}).get("posts", 0) or 0), 20) / 2  # çok tartışılan = rekabet yüksek
    return round(s, 2)


def catalog(problems: list[dict], today: dt.date | None = None) -> dict:
    today = today or dt.date.today()
    rows, prized_all = [], 0
    for p in problems:
        amt = _amount(p.get("prize"))
        state = str((p.get("status") or {}).get("state", ""))
        if amt:
            prized_all += 1
        if not amt or not state.startswith(OPEN_STATES):
            continue
        n = str(p.get("number"))
        rows.append({"number": n, "url": f"https://www.erdosproblems.com/{n}", "prize_usd": amt, "status": state,
                     "tags": p.get("tags") or [], "oeis": _oeis(p),
                     "forum_posts": int((p.get("forum") or {}).get("posts", 0) or 0),
                     "attack_score": score(p), **({"assessment": NOTES[n]} if n in NOTES else {})})
    rows.sort(key=lambda r: (-r["attack_score"], -r["prize_usd"]))
    falsifiable_unprized = sum(1 for p in problems if not _amount(p.get("prize"))
                               and str((p.get("status") or {}).get("state", "")).startswith(("falsifiable", "verifiable", "decidable")))
    return {"date": today.isoformat(), "source": SOURCE, "source_url": SOURCE_URL, "evidence_class": "E",
            "totals": {"problems": len(problems), "prized": prized_all, "open_prized": len(rows),
                       "open_prize_usd": sum(r["prize_usd"] for r in rows),
                       "computational_unprized": falsifiable_unprized},
            "note": "Puan sezgiseldir (saldırılabilirlik, başarı olasılığı değil). Ödül uzman doğrulaması ve yayınla kazanılır.",
            "problems": rows}


def load_yaml(text: str) -> list[dict]:
    data = yaml.safe_load(text)
    if not isinstance(data, list):
        raise ValueError("beklenen biçim: problem listesi")
    return [p for p in data if isinstance(p, dict) and "number" in p]


def run(root: Path, text: str, today: dt.date | None = None) -> dict:
    cat = catalog(load_yaml(text), today)
    d = root / OUT_DIR
    d.mkdir(parents=True, exist_ok=True)
    (d / "erdos-catalog.json").write_text(json.dumps(cat, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return cat
