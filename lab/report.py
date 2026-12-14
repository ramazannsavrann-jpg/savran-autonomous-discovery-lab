"""Haftalık rapor → reports/weekly/YYYY-Www.md

İçerik: haftanın yeni kayıtları (proje başına en iyi 10), deneyler ve önceki sonuçla
karşılaştırmaları, başarısız denemeler, hipotez durumu, tarama hataları, istek ve
GitHub Actions dakika kullanımı. Yalnız diskteki kayıtlardan üretilir; ağ kullanmaz.
"""
from __future__ import annotations

import datetime as dt
import json
import math
import re
from collections import Counter
from pathlib import Path

import yaml

from lab import competitors, hypothesis, stats
from lab.config import Lab

WEEK_RE = re.compile(r"^(\d{4})-W(\d{2})$")
FREE_PRIVATE_MINUTES = 2000  # GitHub Free, özel repo, aylık (bkz. docs/LIMITLER.md)

EVIDENCE = ("A bilimsel olarak kanıtlanmış · B gerçek deneyle doğrulanmış · C simülasyonla desteklenmiş · "
            "D teorik olarak mümkün görünen hipotez · E henüz test edilmemiş fikir · "
            "F mevcut bilgilerle mümkün görünmüyor")


def week_of(d: dt.date) -> str:
    y, w, _ = d.isocalendar()
    return f"{y}-W{w:02d}"


def week_range(week: str) -> tuple[dt.date, dt.date]:
    m = WEEK_RE.match(week or "")
    if not m:
        raise ValueError(f"hafta YYYY-Www biçiminde olmalı (ör. 2026-W48): {week!r}")
    try:
        start = dt.date.fromisocalendar(int(m.group(1)), int(m.group(2)), 1)
    except ValueError as e:
        raise ValueError(f"geçersiz hafta: {week}") from e
    return start, start + dt.timedelta(days=6)


def _jsonl(p: Path) -> list[dict]:
    if not p.exists():
        return []
    out = []
    for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            out.append({"_bozuk_satir": i, "_dosya": p.name})
    return out


def _date(s: str | None) -> dt.date | None:
    try:
        return dt.date.fromisoformat((s or "")[:10])
    except ValueError:
        return None


def log_run(lab: Lab, workflow: str, status: str, seconds: int, url: str = "",
            now: dt.datetime | None = None) -> dict:
    """Bir workflow çalışmasını kaydeder. GitHub her işi dakikaya yukarı yuvarlar."""
    now = now or dt.datetime.now(dt.timezone.utc)
    rec = {"ts": now.isoformat(timespec="seconds"), "workflow": workflow, "status": status,
           "seconds": max(0, int(seconds)), "billed_minutes": max(1, math.ceil(max(0, seconds) / 60)),
           "url": url}
    p = lab.root / "research" / "actions-log.jsonl"
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    return rec


def collect(lab: Lab, week: str) -> dict:
    start, end = week_range(week)
    inw = lambda d: d is not None and start <= d <= end  # noqa: E731
    R = lab.root / "research"

    records: dict[str, list[dict]] = {}
    for pid in lab.projects:
        recs = []
        d = start
        while d <= end:
            f = R / "inbox" / d.isoformat() / f"{pid}.json"
            if f.exists():
                try:
                    recs += json.loads(f.read_text(encoding="utf-8"))
                except json.JSONDecodeError:
                    pass
            d += dt.timedelta(days=1)
        recs.sort(key=lambda r: (-(r.get("projects") or {}).get(pid, 0), r.get("title", "")))
        records[pid] = recs

    experiments = []
    for f in sorted((R / "experiments").glob("EXP-*.json")):
        try:
            e = json.loads(f.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        if inw(_date(e.get("started"))):
            experiments.append(e)
    experiments.sort(key=lambda e: (e.get("started", ""), len(e.get("id", "")), e.get("id", "")))

    failed = []
    for f in sorted((R / "failed-attempts").glob("EXP-*.md")):
        m = re.match(r"EXP-(\d{8})-", f.name)
        d = dt.datetime.strptime(m.group(1), "%Y%m%d").date() if m else None
        if inw(d):
            text = f.read_text(encoding="utf-8")
            failed.append({"file": f"research/failed-attempts/{f.name}",
                           "analysed": "DOLDURULACAK" not in text})

    scans = [s for s in _jsonl(R / "scan-log.jsonl") if inw(_date(s.get("date")))]
    runs = [r for r in _jsonl(R / "actions-log.jsonl") if inw(_date(r.get("ts")))]

    hyps = []
    for f in sorted((R / "hypotheses").rglob("*.yaml")):
        try:
            doc = yaml.safe_load(f.read_text(encoding="utf-8")) or {}
        except yaml.YAMLError:
            doc = {}
        hyps.append({"id": doc.get("id", f.stem), "project": doc.get("project", "?"),
                     "status": doc.get("status", "?"), "evidence": doc.get("evidence_class", "?"),
                     "title": doc.get("title", "")})
    gap_runs = []
    for f in sorted((R / "gaps").glob("*.json")):
        if start.isoformat() <= f.stem <= end.isoformat():
            try:
                gap_runs.append(json.loads(f.read_text(encoding="utf-8")))
            except json.JSONDecodeError:
                pass
    backtest = None
    for f in sorted((R / "lbd").glob("backtest-*.json"), reverse=True):
        if f.stem.removeprefix("backtest-") <= end.isoformat():
            backtest = json.loads(f.read_text(encoding="utf-8"))
            break
    conj = None
    for e in reversed(experiments):
        if e.get("experiment") == "conjecture_search" and e.get("conjectures") is not None:
            conj = e
            break
    conj_docs = []
    for f in sorted((R / "conjectures").glob("EXP-*.json")):
        day = f.stem[4:12]
        if start.strftime("%Y%m%d") <= day <= end.strftime("%Y%m%d"):
            try:
                conj_docs.append(json.loads(f.read_text(encoding="utf-8")))
            except json.JSONDecodeError:
                pass
    comp = competitors.compare(lab, end, records)
    opp = None
    for f in sorted((R / "opportunities").glob("*.json"), reverse=True):
        if start.isoformat() <= f.stem <= end.isoformat():
            opp = json.loads(f.read_text(encoding="utf-8"))
            break
    proposals = []
    for f in sorted((R / "proposals").rglob("P-*.yaml")):
        try:
            doc = yaml.safe_load(f.read_text(encoding="utf-8")) or {}
        except yaml.YAMLError:
            continue
        if inw(_date(str(doc.get("created")))):
            proposals.append(doc)
    return {"week": week, "start": start, "end": end, "records": records, "experiments": experiments,
            "gaps": gap_runs, "lbd_backtest": backtest, "conjectures": conj, "conjecture_docs": conj_docs,
            "gap_backtest": next((json.loads(f.read_text(encoding="utf-8"))
                                  for f in sorted((R / "gaps").glob("backtest-*-all.json"))[-1:]), None),
            "text_backtest": next((json.loads(f.read_text(encoding="utf-8"))
                                   for f in sorted((R / "gaps").glob("textbacktest-*-all.json"))[-1:]), None),
            "competitors": comp, "opportunities": opp, "proposals": proposals, "stats": stats.all_groups(lab),
            "discoveries": sorted(p.name for p in (R / "discoveries").glob("*.md")),
            "failed": failed, "scans": scans, "runs": runs, "hypotheses": hyps,
            "hypothesis_errors": hypothesis.validate_all(lab)}


def _cell(x) -> str:
    return str(x).replace("|", "\\|").replace("\n", " ")


def render(lab: Lab, c: dict, top: int = 10) -> str:
    L = [f"# Haftalık laboratuvar raporu — {c['week']}", "",
         f"Dönem: {c['start']} – {c['end']} · Üretim: kayıtlardan otomatik · Kanıt sınıfları: {EVIDENCE}", ""]

    exps, scans, runs = c["experiments"], c["scans"], c["runs"]
    st = Counter(e.get("status") for e in exps)
    n_new = sum(len(v) for v in c["records"].values())
    L += ["## Özet", "",
          f"- Tarama: **{len(scans)}** · istek: **{sum(s.get('requests', 0) for s in scans)}** · "
          f"yeni kayıt (proje atamaları dahil): **{n_new}** · tekrar ayıklanan: "
          f"**{sum(s.get('duplicates', 0) for s in scans)}**",
          f"- Deney: **{len(exps)}** ({', '.join(f'{k}: {v}' for k, v in sorted(st.items())) or 'yok'})",
          f"- Başarısız deney kaydı: **{len(c['failed'])}** "
          f"(analizi bekleyen: {sum(not f['analysed'] for f in c['failed'])})",
          f"- Hipotez: **{len(c['hypotheses'])}** · doğrulama hatalı dosya: **{len(c['hypothesis_errors'])}**", ""]

    L += [f"## Yeni kayıtlar (proje başına en iyi {top})", "",
          "> Kayıtlar dış kaynaktır, laboratuvarca doğrulanmamıştır (sınıf E). "
          "Güvenilirlik: preprint = hakemsiz · indexed-publication = DOI kayıtlı/indeksli · open-source-code = kod "
          "(çalıştırılmadı) · open-dataset = açık veri · model-hub = model kaydı · official-doc = resmî kaynak.", ""]
    for pid, recs in c["records"].items():
        p = lab.projects[pid]
        src = Counter(r.get("source") for r in recs)
        L.append(f"### {p.name} — {len(recs)} kayıt"
                 + (f" ({', '.join(f'{k} {v}' for k, v in sorted(src.items()))})" if recs else ""))
        L.append("")
        if not recs:
            L += ["_Bu hafta yeni kayıt yok._", ""]
            continue
        for r in recs[:top]:
            L.append(f"- [{_cell(r.get('title', '?'))}]({r.get('url', '')}) — {r.get('source')}, "
                     f"{r.get('reliability')}, {r.get('published') or 'tarih yok'}, "
                     f"puan {(r.get('projects') or {}).get(pid, 0)}")
        L.append("")

    L += ["## Keşif üretimi: küresel boşluklar (sınıf E — test edilmemiş hipotez)", ""]
    gap_runs = c.get("gaps") or []
    if not gap_runs:
        L += ["_Bu hafta boşluk madenciliği yok (`python -m lab gaps`)._", ""]
    else:
        L += ["Boşluk oranı = komşu kavramlar üzerinden öngörülen / gerçekte gözlenen birlikte anılma (OpenAlex, dünya). "
              "Yapaylık riski işaretli olanlar elenmiştir.", "",
              "| Kavram A | Kavram C | Öngörülen | Gözlenen | Oran | Metin kontrolü | Ortak bağlantılar |",
              "|---|---|---|---|---|---|---|"]
        for gap_run in gap_runs:
            for sd in gap_run.get("seeds", []):
                for g in [x for x in sd.get("gaps", []) if not x.get("artifact_risk")][:3]:
                    tc = g.get("text_check") or {}
                    tcs = f"{tc['verdict']} (p={tc.get('p_value', '-')})" if tc else "yapılmadı"
                    L.append(f"| {_cell(g['a'])} | {_cell(g['c'])} | {g.get('path_predicted', '-')} | {g['observed']} | "
                             f"×{g.get('gap_ratio', '-')} | {_cell(tcs)} | {_cell(', '.join(g['via'][:3]))} |")
        L.append("")
    bt = c.get("lbd_backtest")
    if bt:
        names = list((bt[0].get("methods") or {}).keys())
        L += ["**Literatür tabanlı keşif — geriye dönük test (P@50; sonraki yıllarda gerçekleşen yeni bağlantı oranı)**", "",
              "| Kesim | Taban | " + " | ".join(names) + " |", "|---|---|" + "---|" * len(names)]
        for r in bt:
            L.append(f"| {r['cutoff']} | {r['base_rate']:.4f} | " + " | ".join(f"{r['methods'].get(n, 0):.2f}" for n in names) + " |")
        L.append("")

    conj = c.get("conjectures")
    if conj:
        L += [f"## Sayısal varsayımlar (sınıf C) — {conj['id']}", "",
              f"Taranan kesir: {conj['metrics'].get('pcfs_scanned')} · ≥30 basamak doğrulanan: "
              f"{conj['metrics'].get('confirmed_30_digits')} · yeniliği bilinmeyen: {conj['metrics'].get('unknown_novelty', '-')}", "",
              "| Kesir | Değer | Basamak | Bilinenlik |", "|---|---|---|---|"]
        for x in conj.get("conjectures", [])[:15]:
            L.append(f"| {_cell(x['formula'])} | {_cell(x['value'])} | {x['digits_matched']} | {_cell(x['novelty'])} |")
        L.append("")

    gb = c.get("gap_backtest")
    if gb:
        L += [f"**Boşluk motoru — geriye dönük test (kesim {gb['cutoff']}, sonrası {gb['cutoff'] + 1}–{gb['post_end']}, "
              f"{len(gb.get('seeds', []))} tohum, sınıf B)**", "", f"_{gb.get('method', '')}_", "",
              "| Grup | Çift | Kapandı | İvmelendi | Ort. ln büyüme | p (rastgele, büyüme) |", "|---|---|---|---|---|---|"]
        for g, r in (gb.get("summary") or {}).items():
            if g.startswith("_"):
                continue
            L.append(f"| {g} | {r['pairs']} | {r['closed']} | {r['accelerated']} | {r['mean_log_growth']} | "
                     f"{r.get('p_vs_random_growth', '-')}{' (eşl. ' + str(r['p_vs_matched_growth']) + ')' if 'p_vs_matched_growth' in r else ''} |")
        L.append("")
    tb = c.get("text_backtest")
    if tb:
        sm = tb.get("summary") or {}
        pr = sm.get("primary") or {}
        L += [f"**H-C1 — kardeş tabanlı metin boşluğu, geriye dönük test** ({tb.get('hypothesis')}, kesim "
              f"{tb['cutoff']}, işlenen tohum {len(tb.get('seeds', []))}, kullanılabilir {sm.get('seeds_used')}, sınıf B)",
              "", "| Grup | Çift | Ort. ln büyüme |", "|---|---|---|"]
        for g in ("gap", "matched", "random"):
            r = sm.get(g) or {}
            L.append(f"| {g} | {r.get('pairs')} | {r.get('mean_log_growth')} |")
        L += ["", f"Birincil test (önceden kayıtlı): {pr.get('n_seeds')} tohum, ort. fark {pr.get('mean_diff')}, "
                  f"p = {pr.get('p')} (eşik {pr.get('threshold')}). **Karar: {sm.get('verdict')}**", ""]
    docs = c.get("conjecture_docs") or []
    if docs:
        L += ["**Formül avı profilleri ve literatür kontrolü** (Cohen 2026 PCF sözlüğü; \"sözlükte yok\" yenilik kanıtı değildir)", "",
              "| Profil | Durum | Taranan | Formül | Sözlükte | İspatlı (Euler tipi, A) | Aday (bilinmeyen) |",
              "|---|---|---|---|---|---|---|"]
        cands = []
        from lab import pcf_proof
        for d in docs:
            conj_l = d.get("conjectures") or []
            unk = [x for x in conj_l if pcf_proof.is_open_candidate(x)]
            cands += unk
            L.append(f"| {d.get('profile') or d['experiment_id']} | {d['status']} | {(d.get('metrics') or {}).get('pcfs_scanned')} | "
                     f"{len(conj_l)} | {(d.get('literature_check') or {}).get('known_in_dictionary', '-')} | "
                     f"{(d.get('proof_check') or {}).get('proved', '-')} | {len(unk)} |")
        L.append("")
        if cands:
            L += ["Bilinmeyen adaylar (sınıf C sayısal; yenilik sınıf E — kontrol edilmedi):", ""]
            for x in cands[:10]:
                L.append(f"- {_cell(x['formula'])} → {_cell(x['value'])} ({x['digits_matched']} basamak)")
            L.append("")

    L += ["## Rakip ve alternatif teknolojiler (ölçülen veri)", ""]
    comp = c.get("competitors") or []
    if not comp:
        L += ["_Henüz rakip ölçümü yok (`python -m lab competitors`)._", ""]
    else:
        L += [f"Anlık görüntü: {comp[0]['snapshot']} · karşılaştırılan: {comp[0]['previous_snapshot'] or 'yok (ilk ölçüm)'}. "
              "Anılma = bu haftanın kayıtlarında adı geçme sayısı.", "",
              "| Proje | Teknoloji | ★ (Δ) | Son sürüm | Son push | HF indirme (Δ) | Anılma | Durum |",
              "|---|---|---|---|---|---|---|---|"]
        for r in sorted(comp, key=lambda r: (r["project"], -(r.get("stars") or 0))):
            def dv(k):
                v, d = r.get(k), r.get(f"{k}_delta")
                return "-" if v is None else (f"{v} ({d:+})" if d is not None else str(v))
            status = "HATA" if r.get("error") else ("arşivlenmiş" if r.get("archived") else "aktif")
            L.append(f"| {r['project']} | {r['name']} | {dv('stars')} | {r.get('latest_release') or '-'} "
                     f"{('(' + r['release_date'] + ')') if r.get('release_date') else ''} | {r.get('pushed_at') or '-'} | "
                     f"{dv('hf_downloads')} | {r.get('mentions', 0)} | {status} |")
        L.append("")

    L += ["## Algoritma fırsatları (sınıf E — dış iddialar, doğrulanmadı)", ""]
    opp = c.get("opportunities")
    if not opp:
        L += ["_Bu hafta fırsat taraması yok (`python -m lab opportunities`)._", ""]
    else:
        L += [f"Tarama: {opp['date']} (son {opp['days']} gün). Puan = alaka + nicel iddia + karmaşıklık + yenilik + "
              "açık kod + etki (atıf/indirme).", ""]
        for pid, items in opp["projects"].items():
            if not items:
                continue
            L.append(f"**{lab.projects[pid].name if pid in lab.projects else pid}**")
            for o in items[:3]:
                cl = ", ".join(f"{x['value']:g}{'×' if x['unit'] == 'x' else x['unit']} {x['metric']}" for x in o["claims"][:3])
                L.append(f"- {o['score']} · [{_cell(o['title'])}]({o['url']}) — {cl or ', '.join(o['complexity'])}"
                         f"{' · açık kod' if o['code_available'] else ''}")
            L.append("")
    props = c.get("proposals") or []
    L += ["## Deney önerileri (otomatik üretildi, çalıştırılmadı)", ""]
    if not props:
        L += ["_Bu hafta yeni öneri yok._", ""]
    else:
        L += ["| Öneri | İddia | Deney | Kaynak |", "|---|---|---|---|"]
        for d in props:
            cl = d.get("claim") or {}
            ex = d.get("experiment") or {}
            L.append(f"| {d.get('id')} | {cl.get('value')}{'×' if cl.get('unit') == 'x' else cl.get('unit')} "
                     f"{cl.get('metric')} | {ex.get('name') or 'yeni modül (PR + onay)'} | "
                     f"[{_cell((d.get('source') or {}).get('title', ''))[:60]}]({(d.get('source') or {}).get('url', '')}) |")
        L.append("")

    L += ["## Deneyler ve karşılaştırma (sınıf B: bu ortamda gerçek ölçüm)", ""]
    if not exps:
        L += ["_Bu hafta deney çalışmadı._", ""]
    else:
        L += ["| Kimlik | Proje | Durum | Ortam | Süre (sn) | Ölçümler | Önceki sonuca göre |", "|---|---|---|---|---|---|---|"]
        for e in exps:
            m = e.get("metrics") or {}
            ms = ", ".join(f"{k}={v}" for k, v in m.items())
            comp = e.get("comparison") or {}
            deltas = ", ".join(f"{k} {d['change_pct']:+}%" for k, d in (comp.get("delta") or {}).items())
            if comp and not comp.get("same_params"):
                deltas = (deltas + " " if deltas else "") + "(parametreler FARKLI)"
            elif comp and not comp.get("same_fingerprint"):
                deltas = (deltas + " " if deltas else "") + "(deney kodu değişmiş)"
            env = e.get("environment") or {}
            L.append(f"| {e['id']} | {e.get('project')} | **{e.get('status')}** | "
                     f"{env.get('runner', '?')}/{env.get('cpus', '?')} çekirdek | {e.get('wall_seconds', '-')} | "
                     f"{_cell(ms) or '-'} | {_cell(deltas) or 'ilk ölçüm'} |")
        L += ["", "> Süre ölçümleri paylaşımlı makinelerde %10–30 oynayabilir; yerel ve Actions ölçümleri "
                  "birbiriyle karşılaştırılmaz.", ""]

    L += ["## Tekrarlı ölçüm istatistiği (tüm zamanlar; aynı kod + parametre + ortam)", ""]
    sg = c.get("stats") or []
    if not sg:
        L += ["_Başarılı ölçüm yok._", ""]
    else:
        L += [f"Karar için n ≥ {stats.MIN_N} ve CV < %{int(stats.MAX_CV * 100)} gerekir. Gerileme = son ölçüm önceki "
              "ortalamadan 2σ'dan fazla kötü.", "",
              "| Deney | Ortam | Metrik | Ortalama ± sd | n | CV | Durum |", "|---|---|---|---|---|---|---|"]
        for g in sg:
            for k, m in g["metrics"].items():
                if k.endswith("_count") or k in ("largest_record", "records_found", "naive_stop"):
                    continue
                status = "yetersiz" if not m["enough"] else ("kararsız" if not m["stable"] else "kararlı")
                if m.get("regression"):
                    status += " · **GERİLEME**"
                sd = f" ± {m['stdev']:.3g}" if m["stdev"] is not None else ""
                cv = f"{m['cv'] * 100:.1f}%" if m["cv"] is not None else "-"
                L.append(f"| {g['experiment']} | {g['runner']} | {k} | {m['mean']:.4g}{sd} | {m['n']} | {cv} | {status} |")
        L.append("")
    disc = c.get("discoveries") or []
    L += ["## Doğrulanmış keşifler (research/discoveries/)", "",
          ("_Henüz yok. Kayıt yalnız kanıt kapısını geçen hipotez için ölçümlerden üretilir._" if not disc
           else "\n".join(f"- `{d}`" for d in disc)), ""]

    L += ["## Başarısız denemeler", ""]
    if not c["failed"]:
        L.append("_Bu hafta başarısız deney yok._")
    for f in c["failed"]:
        L.append(f"- `{f['file']}` — analiz: {'yazıldı' if f['analysed'] else '**BEKLİYOR** (DOLDURULACAK)'}")
    L.append("")

    L += ["## Hipotez durumu", ""]
    if not c["hypotheses"]:
        L.append("_Henüz hipotez yok._ Girdi için: `python -m lab hypothesis inputs <proje>`")
    else:
        L += ["| Kimlik | Proje | Durum | Kanıt | Başlık |", "|---|---|---|---|---|"]
        for h in c["hypotheses"]:
            L.append(f"| {h['id']} | {h['project']} | {h['status']} | {h['evidence']} | {_cell(h['title'])} |")
    for f, errs in c["hypothesis_errors"].items():
        L.append(f"- `{f}`: {'; '.join(errs)}")
    L.append("")

    L += ["## Tarama hataları", ""]
    errs = [(s.get("date"), e) for s in scans for e in (s.get("errors") or [])]
    if not errs:
        L.append("_Hata yok._")
    for d, e in errs:
        L.append(f"- {d} · {e.get('source')} · `{_cell(e.get('query', ''))}`: {_cell(e.get('error', ''))}")
    L.append("")

    L += ["## Kaynak kullanımı", ""]
    mins = sum(r.get("billed_minutes", 0) for r in runs)
    fails = [r for r in runs if r.get("status") not in ("success", "ok")]
    L += [f"- Dış istek: {sum(s.get('requests', 0) for s in scans)} "
          f"(tarama başına sınır {lab.budget['max_queries_per_run']})",
          f"- Kayıtlı GitHub Actions çalışması: {len(runs)} · faturalanabilir dakika: **{mins}** "
          f"({_monthly_estimate(runs, mins)}; özel repoda ücretsiz kota {FREE_PRIVATE_MINUTES} dk, "
          "herkese açık repoda standart runner ücretsiz)",
          "- Not: CI çalışmaları veri yazmadığı için bu sayıya dahil değil; kesin değer GitHub → Settings → Billing."]
    for r in fails:
        L.append(f"- Başarısız workflow: {r.get('ts')} `{r.get('workflow')}` → {r.get('status')} {r.get('url', '')}")
    L.append("")
    return "\n".join(L)


def _monthly_estimate(runs: list[dict], mins: int) -> str:
    """Kaydı olan gün başına ortalamadan 30 günlük tahmin. Az günlük veriyle tahmin kabadır."""
    days = {(r.get("ts") or "")[:10] for r in runs if r.get("ts")}
    if not days:
        return "aylık tahmin: veri yok"
    est = round(mins / len(days) * 30)
    note = " — 7 günden az veri, kaba tahmin" if len(days) < 7 else ""
    return f"aylık tahmin ≈ {est} dk ({len(days)} günlük kayıttan{note})"


def write(lab: Lab, week: str) -> Path:
    c = collect(lab, week)
    out = lab.root / "reports" / "weekly" / f"{week}.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render(lab, c), encoding="utf-8")
    return out
