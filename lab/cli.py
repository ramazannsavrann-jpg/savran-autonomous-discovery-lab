"""Komut satırı: `python -m lab <komut>`.

  projects                                   projeleri ve ayarları doğrula/listele
  experiments                                izinli deneyler ve son sonuçları
  scan [--project P] [--source S] [--skip-if-done]
  report [--week YYYY-Www | --previous]      haftalık rapor → reports/weekly/
  experiment run <ad> [--param k=v ...] [--force]
  experiment run --scheduled [--force]       config'deki `scheduled` listesi
  hypothesis new <proje> "<başlık>" [--source URL ...]
  hypothesis validate
  hypothesis inputs <proje> [--days N] [--top N]
  log-run --workflow W --status S --seconds N [--url U]   (GitHub Actions kaydı)
  istek-yeni <id> <url> [<url> ...] [--amac METİN]          istek dalı için istek dosyası
  istek-isle                                  bekleyen istekleri indir (GitHub Actions'ta çalışır)
  competitors                                 rakip/alternatif teknolojilerin günlük ölçümü
  opportunities [--days 7] [--top 10] [--per-project 3]   algoritma fırsatları + deney önerileri
  stats [<deney>]                             tekrarlı ölçüm istatistiği (n, ortalama, sapma, CV)
  discoveries [--dry-run]                     keşif kapısı: kriteri geçen hipotezleri research/discoveries/'e yaz
  gaps [--seed KAVRAM ...]                    küresel boşluk madenciliği (OpenAlex) → research/gaps/
  conjectures run|check [--profile P]          formül avı profilleri + literatür kontrolü (Cohen 2026 sözlüğü)
  lbd fetch|backtest|predict                  literatür tabanlı keşif: derlem, geriye dönük test, tahmin

Çıkış kodları: 0 başarılı · 1 iş başarısız (deney/tarama/hipotez) · 2 reddedildi/geçersiz girdi.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path

import yaml

from lab import (competitors, discoveries, gaps, hypothesis, istek, lbd, opportunities, report, research,
                 sources, stats)
from lab.http import Client
from lab.config import ConfigError, load
from lab.experiments import runner


def _parse_param(s: str) -> tuple[str, object]:
    if "=" not in s:
        raise argparse.ArgumentTypeError(f"parametre k=v biçiminde olmalı: {s!r}")
    k, v = s.split("=", 1)
    k = k.strip()
    if not k.isidentifier():
        raise argparse.ArgumentTypeError(f"geçersiz parametre adı: {k!r}")
    low = v.strip().lower()
    if low in ("true", "false"):
        return k, low == "true"
    for cast in (int, float):
        try:
            return k, cast(v)
        except ValueError:
            pass
    return k, v


def cmd_projects(lab, a) -> int:
    print(f"Ayarlar geçerli · ücretli API: {lab.budget['paid_apis_allowed']} · "
          f"tarama başına en çok {lab.budget['max_queries_per_run']} istek")
    for pid, p in lab.projects.items():
        nq = sum(len(v) for v in p.queries.values())
        print(f"- {pid}: {p.name} · {nq} sorgu · {len(p.keywords)} anahtar kelime"
              + (f" · repo {p.repo}" if p.repo else ""))
    return 0


def cmd_experiments(lab, a) -> int:
    exps = lab.config["experiments"]
    sched = set(exps.get("scheduled", []))
    for name, spec in exps["allowed"].items():
        hist = runner.history(lab, name)
        last = hist[-1] if hist else None
        tail = f"son: {last['status']} {last['started']}" if last else "henüz çalışmadı"
        print(f"- {name} [{spec['project']}] {spec['timeout_seconds']} sn / {spec['memory_mb']} MB"
              f"{' · programlı' if name in sched else ''} · {len(hist)} kayıt · {tail}")
    return 0


def cmd_scan(lab, a) -> int:
    today = dt.date.today()
    if a.skip_if_done and _scanned_today(lab, today):
        print(f"{today}: bugün hatasız tarama zaten yapılmış; atlandı (--skip-if-done).")
        return 0
    st = research.scan(lab, only_project=a.project, only_source=a.source)
    print(f"{st['date']}: {st['requests']} istek · {st['fetched']} kayıt · {st['new']} yeni · "
          f"{st['duplicates']} tekrar · {len(st['errors'])} hata")
    for pid, n in st["per_project"].items():
        print(f"  {pid}: bugün toplam {n} yeni kayıt")
    for e in st["errors"]:
        print(f"  HATA {e.get('source')} {e.get('query')!r}: {e['error']}", file=sys.stderr)
    # Hiç kayıt alınamadıysa ve hata varsa başarısız say (workflow kırmızı görünsün).
    return 1 if st["errors"] and st["fetched"] == 0 else 0


def _scanned_today(lab, today: dt.date) -> bool:
    """Bugün hatasız ve TAM (tüm sorguları kapsayan) bir tarama var mı? Tek projelik ya da
    tek kaynaklık elle taramalar sayılmaz."""
    p = lab.root / "research" / "scan-log.jsonl"
    if not p.exists():
        return False
    enabled = {s for s, c in lab.config["sources"].items() if c.get("enabled")}
    full = min(lab.budget["max_queries_per_run"],
               sum(len(q) for pr in lab.projects.values() for s, q in pr.queries.items() if s in enabled))
    for line in p.read_text(encoding="utf-8").splitlines():
        try:
            e = json.loads(line)
        except json.JSONDecodeError:
            continue
        if e.get("date") == today.isoformat() and not e.get("errors") and e.get("requests", 0) >= full:
            return True
    return False


def cmd_report(lab, a) -> int:
    try:
        week = a.week or report.week_of(dt.date.today() - (dt.timedelta(days=7) if a.previous else dt.timedelta()))
        path = report.write(lab, week)
    except ValueError as e:
        print(f"HATA: {e}", file=sys.stderr)
        return 2
    print(f"Haftalık rapor yazıldı: {path.relative_to(lab.root)}")
    return 0


def cmd_experiment(lab, a) -> int:
    if a.scheduled:
        if a.name or a.param:
            print("HATA: --scheduled ile deney adı/parametre verilmez", file=sys.stderr)
            return 2
        names = list(lab.config["experiments"].get("scheduled", []))
    elif a.name:
        names = [a.name]
    else:
        print("HATA: deney adı ya da --scheduled gerekli", file=sys.stderr)
        return 2
    params = dict(a.param or [])
    if a.until_target:
        names = [n for n in names for _ in range(int(lab.config["experiments"].get("repeat_target", 3)))]
    rc = 0
    for name in names:
        try:
            rec = runner.run(lab, name, params or None, force=a.force)
        except runner.NotAllowed as e:
            print(f"REDDEDİLDİ: {e}", file=sys.stderr)
            return 2
        except ValueError as e:
            print(f"HATA: {e}", file=sys.stderr)
            return 2
        if rec.get("skipped"):
            print(f"[atlandı] {name}: {rec['reason']} ({rec['id']})")
            continue
        print(f"[{rec['status']}] {rec['id']} · {rec.get('wall_seconds', '-')} sn · "
              f"{json.dumps(rec.get('metrics') or {}, ensure_ascii=False)}")
        if rec.get("comparison"):
            c = rec["comparison"]
            if not c["same_params"]:
                print(f"    (karşılaştırma {c['previous_id']} ile; parametreler FARKLI)")
            elif not c["same_fingerprint"]:
                print(f"    (karşılaştırma {c['previous_id']} ile; deney kodu değişmiş)")
            for k, d in c["delta"].items():
                print(f"    {k}: {d['previous']} → {d['current']} ({d['change_pct']:+}%)")
        if rec["status"] != "ok":
            rc = 1
            print(f"    hata: {(rec.get('error') or rec.get('notes') or '')[-300:]}", file=sys.stderr)
    return rc


def cmd_hypothesis(lab, a) -> int:
    if a.hyp_cmd == "new":
        try:
            p = hypothesis.new(lab, a.project, a.title, sources=a.source or [])
        except ValueError as e:
            print(f"HATA: {e}", file=sys.stderr)
            return 2
        print(f"Taslak oluşturuldu: {p.relative_to(lab.root)}")
        return 0
    if a.hyp_cmd == "validate":
        errs = hypothesis.validate_all(lab)
        total = len(list((lab.root / "research" / "hypotheses").rglob("*.yaml")))
        if not errs:
            print(f"{total} hipotez dosyası geçerli.")
            return 0
        for f, es in errs.items():
            print(f"{f}:", file=sys.stderr)
            for e in es:
                print(f"  - {e}", file=sys.stderr)
        return 1
    if a.hyp_cmd == "inputs":
        if a.project not in lab.projects:
            print(f"HATA: bilinmeyen proje: {a.project}", file=sys.stderr)
            return 2
        recs = hypothesis.inputs(lab, a.project, days=a.days, top=a.top)
        if not recs:
            print(f"Son {a.days} günde {a.project} için kayıt yok.")
        for r in recs:
            print(f"- [{r['projects'].get(a.project, 0)}] {r['title']} ({r['source']}, "
                  f"{r['reliability']}, {r.get('published') or 'tarih yok'})\n  {r['url']}")
        return 0
    return 2


def cmd_log_run(lab, a) -> int:
    rec = report.log_run(lab, a.workflow, a.status, a.seconds, a.url)
    print(f"Kaydedildi: {rec['workflow']} {rec['status']} {rec['billed_minutes']} dk")
    return 0


def cmd_istek_yeni(lab, a) -> int:
    d = lab.root / istek.ISTEK_DIR / a.id
    p = d / "istek.yaml"
    if p.exists():
        print(f"HATA: zaten var: {p.relative_to(lab.root)}", file=sys.stderr)
        return 2
    d.mkdir(parents=True, exist_ok=True)
    p.write_text(yaml.safe_dump({"id": a.id, "amac": a.amac or "", "urls": a.urls},
                                allow_unicode=True, sort_keys=False), encoding="utf-8")
    try:
        istek.load_request(p)
        for u in a.urls:
            if not u.startswith("https://"):
                raise istek.IstekHatasi(f"yalnız https: {u}")
    except istek.IstekHatasi as e:
        p.unlink()
        print(f"HATA: {e}", file=sys.stderr)
        return 2
    print(f"İstek yazıldı: {p.relative_to(lab.root)} — istek/{a.id} dalına itin.")
    return 0


def cmd_istek_isle(lab, a) -> int:
    done = istek.process(lab.root)
    if not done:
        print("Bekleyen istek yok.")
        return 0
    rc = 0
    for s in done:
        if s.get("error"):
            rc = 1
            print(f"[hata] {s['id']}: {s['error']}", file=sys.stderr)
            continue
        for r in s["results"]:
            if r.get("error"):
                rc = 1
                print(f"[hata] {s['id']} {r['url']}: {r['error']}", file=sys.stderr)
            else:
                print(f"[{r['status']}] {s['id']} {r['url']} → {r['file']} ({r['bytes']} bayt"
                      f"{', KESİLDİ' if r['truncated'] else ''})")
    return rc


def cmd_competitors(lab, a) -> int:
    snap = competitors.snapshot(lab)
    ok = [i for i in snap["items"] if not i.get("error")]
    print(f"{snap['date']}: {len(ok)}/{len(snap['items'])} rakip ölçüldü · {snap['requests']} istek")
    for i in ok:
        print(f"  [{i['project']}] {i['name']}: ★{i.get('stars', '-')} · son sürüm {i.get('latest_release') or '-'}"
              f" ({i.get('release_date') or '-'}) · son push {i.get('pushed_at') or '-'}"
              + (f" · HF indirme {i['hf_downloads']}" if i.get("hf_downloads") is not None else "")
              + (" · ARŞİVLENMİŞ" if i.get("archived") else ""))
    for e in snap["errors"]:
        print(f"  HATA {e['name']}: {e['error']}", file=sys.stderr)
    return 1 if snap["items"] and not ok else 0


def cmd_opportunities(lab, a) -> int:
    res = opportunities.find(lab, days=a.days, top=a.top)
    for pid, items in res["projects"].items():
        print(f"[{pid}] {len(items)} fırsat (sınıf E — dış iddia, doğrulanmadı)")
        for o in items[:5]:
            claims = ", ".join(f"{c['value']:g}{'×' if c['unit'] == 'x' else c['unit']} {c['metric']}"
                               for c in o["claims"][:3])
            print(f"  {o['score']:>5} · {(o['title'] or '')[:70]} · {claims or ', '.join(o['complexity'])}"
                  f"{' · kod açık' if o['code_available'] else ''}")
    written = opportunities.propose(lab, res, per_project=a.per_project)
    print(f"{len(written)} yeni deney önerisi: " + ", ".join(p.stem for p in written) if written
          else "Yeni deney önerisi yok (fırsatlar daha önce önerilmiş ya da nicel iddia yok).")
    return 0


def cmd_stats(lab, a) -> int:
    gs = stats.groups(lab, a.name) if a.name else stats.all_groups(lab)
    if a.name and a.name not in lab.config["experiments"]["allowed"]:
        print(f"HATA: izinli deney değil: {a.name}", file=sys.stderr)
        return 2
    if not gs:
        print("Başarılı ölçüm yok.")
    for g in gs:
        print(f"{g['experiment']} [{g['runner']}] parmak izi {g['fingerprint']} · {g['runs']} ölçüm · {g['params']}")
        for k, m in g["metrics"].items():
            flag = ("" if m["enough"] else " · YETERSİZ (n<3)") + (" · KARARSIZ" if m["enough"] and not m["stable"] else "") \
                + (" · GERİLEME" if m.get("regression") else "")
            sd = f"±{m['stdev']:.4g}" if m["stdev"] is not None else ""
            cv = f" CV {m['cv'] * 100:.1f}%" if m["cv"] is not None else ""
            print(f"  {k}: {m['mean']:.6g}{sd} (n={m['n']}{cv}){flag}")
    return 0


def cmd_discoveries(lab, a) -> int:
    res = discoveries.check(lab, write=not a.dry_run)
    if not res:
        print("Keşif adayı yok ('supported' durumda hipotez yok). Keşif uydurulmaz.")
        return 0
    for r in res:
        if r["ok"]:
            print(f"[KEŞİF] {r['id']} → {r.get('written', '(dry-run)')}")
        else:
            print(f"[geçmedi] {r.get('id') or r['file']}: " + "; ".join(r["reasons"]))
    return 0


def _rotation(items: list, per_run: int, today: dt.date) -> list:
    if not items:
        return []
    start = (today.isocalendar()[1] * per_run) % len(items)
    return [items[(start + i) % len(items)] for i in range(min(per_run, len(items)))]


def cmd_gaps(lab, a) -> int:
    cfg = lab.config.get("discovery") or {}
    seeds = a.seed or _rotation(cfg.get("gap_seeds", []), cfg.get("gap_seeds_per_run", 3), dt.date.today())
    if not seeds:
        print("HATA: tohum kavram yok (config discovery.gap_seeds)", file=sys.stderr)
        return 2
    if a.text_null:
        from lab import gaps_text
        cut = a.cutoff or int(cfg.get("gap_backtest_cutoff", 2018))
        out = gaps_text.null_report(lab, cutoff=cut, sims=a.sims)
        if "error" in out:
            print(f"HATA: {out['error']}", file=sys.stderr)
            return 2
        c = out["calibration"]
        print(f"H-C1 sıfır modeli (kesim {cut}, ağsız, kayıtlı veri) · satır varyansı gözlenen {c['observed_var']} / "
              f"Poisson {c['poisson_var']} → trend_sd {c['trend_sd']}")
        for key in ("poisson", "calibrated"):
            n = out[key]
            print(f"  {key:10} gözlenen {n['observed']} · sıfır ort. {n['null_mean']} "
                  f"[%5 {n['null_q05']}, %95 {n['null_q95']}] · p = {n['p_null']}")
        print(f"  karar: {out['verdict']}")
        return 0
    client = Client(cfg.get("gap_max_requests", 150), 1.0, lab.budget["http_timeout_seconds"])
    if a.text_backtest:
        from lab import gaps_text
        cut = a.cutoff or int(cfg.get("gap_backtest_cutoff", 2018))
        todo = a.seed or gaps_text.pending(lab, cfg.get("gap_seeds", []), cutoff=cut)[
            :int(cfg.get("gap_textbacktest_seeds_per_run", 2))]
        if not todo:
            print("H-C1 metin boşluğu geriye dönük testi: bütün tohumlar işlendi")
        out = gaps_text.run(lab, Client(cfg.get("gap_textbacktest_max_requests", 200), 1.0,
                                        lab.budget["http_timeout_seconds"]), todo, cutoff=cut)
        for e in out["errors"]:
            print(f"HATA {e['seed']}: {e['error']}", file=sys.stderr)
        sm = out["summary"]
        print(f"H-C1 (kesim {cut}) · {out['requests']} istek · işlenen tohum {len(out['done'])} · kullanılabilir "
              f"{sm['seeds_used']} (sınıf B)")
        for x in sm["_excluded"]:
            print(f"  dışlandı: {x}")
        for g in ("gap", "matched", "random"):
            print(f"  {g:8} çift {sm[g]['pairs']:3} · ort. ln büyüme {sm[g]['mean_log_growth']}")
        pr = sm["primary"]
        print(f"  birincil: {pr['n_seeds']} tohum · ort. fark {pr['mean_diff']} · p = {pr['p']} (eşik {pr['threshold']})")
        print(f"  karar: {sm['verdict']}")
        return 1 if out["errors"] and len(out["errors"]) >= len(todo) else 0
    if a.backtest:
        cut = a.cutoff or int(cfg.get("gap_backtest_cutoff", 2018))
        bseeds = a.seed or _rotation(cfg.get("gap_seeds", []), cfg.get("gap_backtest_seeds_per_run", 1), dt.date.today())
        out = gaps.run_backtest(lab, Client(cfg.get("gap_backtest_max_requests", 200), 1.0,
                                            lab.budget["http_timeout_seconds"]), bseeds, cutoff=cut)
        for e in out["errors"]:
            print(f"HATA {e['seed']}: {e['error']}", file=sys.stderr)
        print(f"Geriye dönük test (kesim {cut}, sonrası {cut + 1}–{out['post_end']}) · {out['requests']} istek · "
              f"birikimli {out['cumulative_seeds']} tohum (sınıf B):")
        if out["cumulative"].get("_excluded"):
            print(f"  dışlanan genç tohumlar: {', '.join(out['cumulative']['_excluded'])}")
        for g, r in out["cumulative"].items():
            if g.startswith("_"):
                continue
            print(f"  {g:8} çift {r['pairs']:3} · kapandı {r['closed']:3} ({r['closed_rate']}) · ivmelendi "
                  f"{r['accelerated']:3} ({r['accelerated_rate']}) · ort. ln büyüme {r['mean_log_growth']} · "
                  f"p(rastgeleden iyi: kapanma/ivme/büyüme) {r.get('p_vs_random_closed', '-')}/"
                  f"{r.get('p_vs_random_accelerated', '-')}/{r.get('p_vs_random_growth', '-')}"
                  + (f" · p(eşleştirilmiş tabandan iyi) {r['p_vs_matched_growth']}" if "p_vs_matched_growth" in r else ""))
        return 1 if out["errors"] and not out["seeds"] else 0
    out = gaps.run(lab, client, seeds)
    for s in out["seeds"]:
        if "error" in s:
            print(f"[{s['seed']}] HATA: {s['error']}", file=sys.stderr)
            continue
        print(f"[{s['a']['name']}] n={s['n_a']} · {s['candidates']} aday · ilk boşluklar (sınıf E):")
        for g in s["gaps"][:5]:
            print(f"  ×{g['gap_ratio']:<7} öngörülen {g['path_predicted']:>7} / gözlenen {g['observed']:>5} → {g['c']}"
                  f"{'  [' + g['artifact_risk'] + ']' if g['artifact_risk'] else ''}")
    for e in out["errors"]:
        print(f"HATA {e['seed']}: {e['error']}", file=sys.stderr)
    print(f"{out['requests']} istek")
    return 1 if out["errors"] and not out["seeds"] else 0


def cmd_contests(lab, a) -> int:
    from lab import contests
    out = contests.run(lab.root, Client(3, 1.0, lab.budget["http_timeout_seconds"]))
    for e in out["errors"]:
        print(f"HATA {e['source']}: {e['error']}", file=sys.stderr)
    print(f"Açık denetim yarışması: {len(out['active'])} (uygunluk puanı sezgisel, E)")
    for r in out["active"]:
        print(f"  [{r['platform']}] {r['name']} · {r['reward_text']} · {r['days_left']} gün kaldı · "
              f"bulgu {r['findings'] if r['findings'] is not None else '-'} · ücret {r['entry_fee_usd']} $ · "
              f"KYC {r['kyc']} · puan {r['fit_score']}")
    print(f"Süresiz hata ödülü programı: {len(out['bounties'])} (tutar = kritik açık için azami ödül)")
    for r in out["bounties"][:5]:
        print(f"  [{r['platform']}] {r['name']} · azami {r['reward_text']} · bulgu {r['findings']}")
    return 1 if len(out["errors"]) == 2 else 0


def cmd_prizes(lab, a) -> int:
    from lab import prizes
    if a.file:
        text = Path(a.file).read_text(encoding="utf-8")
    else:
        text = Client(2, 1.0, lab.budget["http_timeout_seconds"]).get(prizes.SOURCE_URL).decode("utf-8")
    cat = prizes.run(lab.root, text)
    t = cat["totals"]
    print(f"Erdős problemleri: {t['problems']} · ödüllü {t['prized']} · açık ödüllü {t['open_prized']} "
          f"(toplam {t['open_prize_usd']} $) · ödülsüz hesaplanabilir {t['computational_unprized']} (sınıf E sıralama)")
    for r in cat["problems"][:a.top]:
        note = (r.get("assessment") or {}).get("class", "")
        print(f"  #{r['number']:>5} {r['prize_usd']:>6} $  puan {r['attack_score']:>5}  {r['status']:<14} "
              f"{', '.join(r['tags'])[:50]} {('[' + note + ']') if note else ''}")
    return 0


def cmd_dashboard(lab, a) -> int:
    from lab import dashboard
    out = Path(a.out) if a.out else lab.root / "_site" / "dashboard.json"
    d = dashboard.write(lab, out)
    print(f"{out} · {out.stat().st_size // 1024} KB · kayıt {d['totals']['records']} · deney {d['totals']['experiments']} · "
          f"hipotez {d['totals']['hypotheses']}")
    return 0


def cmd_conjectures(lab, a) -> int:
    from lab import pcf_literature, pcf_proof
    spec = lab.config["experiments"]["allowed"]["conjecture_search"]
    profiles = spec.get("profiles") or {}
    out_dir = lab.root / "research" / "conjectures"
    out_dir.mkdir(parents=True, exist_ok=True)
    if a.conj_cmd == "run":
        names = list(profiles) if a.profile in (None, "all") else [a.profile]
        if any(n not in profiles for n in names):
            print(f"HATA: profil yok; seçenekler: {', '.join(profiles)}", file=sys.stderr)
            return 2
        recs = []
        for n in names:
            rec = runner.run(lab, "conjecture_search", {**spec.get("default_params", {}), **profiles[n]}, force=a.force)
            rec["_profile"] = n
            recs.append(rec)
    else:
        recs = []
        for f in sorted((lab.root / "research" / "experiments").glob("EXP-*-conjecture_search*.json")):
            rec = json.loads(f.read_text(encoding="utf-8"))
            if rec.get("conjectures") is not None:
                recs.append(rec)
        if a.id == "all":
            pass
        elif a.id:
            recs = [r for r in recs if r["id"] == a.id]
        else:
            recs = recs[-1:]
    rc = 0
    proof_cache: dict = {}
    for rec in recs:
        if rec.get("skipped"):
            print(f"[atlandı] {rec.get('_profile', '')}: {rec['reason']} ({rec['id']})")
        conj = rec.get("conjectures") or []
        summ = pcf_literature.annotate(lab.root, conj)
        psumm = pcf_proof.annotate_proofs(conj, proof_cache) if not getattr(a, "no_proof", False) else None
        prof = rec.get("_profile") or next((k for k, v in profiles.items()
                                            if all(rec["params"].get(x) == y for x, y in v.items())), None)
        doc = {"experiment_id": rec["id"], "profile": prof, "status": rec["status"], "params": rec["params"],
               "metrics": rec.get("metrics"), "controls": rec.get("controls"), "literature_check": summ,
               "proof_check": psumm, "conjectures": conj,
               "evidence_class": "C (sayısal); 'proof' alanı ispatlandı ise A (Euler tipi: yeni değil); "
                                 "yenilik: sözlükte yok ≠ yeni (E)"}
        (out_dir / f"{rec['id']}.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        unknown = [c for c in conj if pcf_proof.is_open_candidate(c)]
        print(f"[{rec['status']}] {prof or rec['id']}: {rec.get('metrics', {}).get('pcfs_scanned')} kesir · "
              f"{len(conj)} formül · sözlükte {summ.get('known_in_dictionary', 0)} · "
              f"ispatlı {psumm['proved'] if psumm else '-'} · aday {len(unknown)}")
        for c in unknown[:10]:
            print(f"    {c['formula']}  →  {c['value']}  ({c['digits_matched']} basamak)")
        rc |= rec["status"] != "ok"
    return int(rc)


def cmd_lbd(lab, a) -> int:
    cfg = lab.config.get("discovery") or {}
    if a.lbd_cmd == "fetch":
        seeds = _rotation(cfg.get("gap_seeds", []), cfg.get("lbd_seeds_per_run", 2), dt.date.today())
        res = lbd.fetch(lab, Client(10, 1.0, lab.budget["http_timeout_seconds"]), seeds, "2012-2025",
                        seed=dt.date.today().toordinal() % 10000)
        print(f"derlem: +{res['added']} → {res['total']} eser · {res['errors'] or 'hata yok'}")
        return 0
    if a.lbd_cmd == "backtest":
        res = lbd.run_backtests(lab, cfg.get("lbd_cutoffs", [2020, 2021, 2022]))
        if not res or not res[0].get("methods"):
            print("Derlem yetersiz.")
            return 0
        names = list(res[0]["methods"])
        print("kesim  taban   " + "  ".join(f"{n:>16}" for n in names))
        for r in res:
            print(f"{r['cutoff']}  {r['base_rate']:.4f}  " + "  ".join(f"{r['methods'].get(n, 0):16.2f}" for n in names))
        return 0
    out = lbd.predict(lab, k=a.k)
    for h in out["hypotheses"][:10]:
        print(f"{h['score']:8.3f}  {h['a']} ↔ {h['c']}  via {[v['b'] for v in h['via'][:3]]}")
    print("Not: yerel derlemde yeni olan çiftlerin çoğu dünyada bilinir; gerçek boşluk için `gaps` kullanın.")
    return 0


def _numeric_budget(d, prefix=""):
    """Bakiye yanıtından yalnız sayısal sınır/kalan alanlarını çıkarır (anahtar ya da kimlik YAZDIRILMAZ)."""
    out = {}
    if isinstance(d, dict):
        for k, v in d.items():
            if any(w in k.lower() for w in ("key", "token", "email", "user", "id")):
                continue
            out.update(_numeric_budget(v, f"{prefix}{k}."))
    elif isinstance(d, (int, float)) and not isinstance(d, bool):
        out[prefix.rstrip(".")] = d
    return out


def cmd_openalex_status(lab, a) -> int:
    import os
    if not os.environ.get("OPENALEX_API_KEY", "").strip():
        print("OPENALEX_API_KEY tanımlı değil: anahtarsız çalışılıyor (günlük $0,10).")
        return 0
    try:
        d = Client(1, 0, lab.budget["http_timeout_seconds"]).get_json("https://api.openalex.org/rate-limit")
    except Exception as e:
        msg = str(e).replace(os.environ.get("OPENALEX_API_KEY", "@@"), "***")
        print(f"HATA: anahtar doğrulanamadı ({type(e).__name__}: {msg[:120]})", file=sys.stderr)
        return 1
    print("OpenAlex anahtarı GEÇERLİ. Bakiye:")
    for k, v in sorted(_numeric_budget(d).items()):
        print(f"  {k}: {v}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="python -m lab", description="SAVRAN Autonomous Discovery Lab")
    ap.add_argument("--root", help="Laboratuvar kökü (varsayılan: config/lab.yaml bulunan üst klasör)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("projects", help="Projeleri ve ayarları doğrula").set_defaults(fn=cmd_projects)
    sub.add_parser("experiments", help="İzinli deneyler").set_defaults(fn=cmd_experiments)

    s = sub.add_parser("scan", help="Araştırma taraması")
    s.add_argument("--project")
    s.add_argument("--source", choices=sorted(sources.ALL))
    s.add_argument("--skip-if-done", action="store_true", help="Bugün hatasız tarama varsa atla")
    s.set_defaults(fn=cmd_scan)

    r = sub.add_parser("report", help="Haftalık rapor")
    g = r.add_mutually_exclusive_group()
    g.add_argument("--week", help="ISO hafta, ör. 2026-W48 (varsayılan: bu hafta)")
    g.add_argument("--previous", action="store_true", help="Önceki ISO hafta")
    r.set_defaults(fn=cmd_report)

    e = sub.add_parser("experiment", help="Deney")
    esub = e.add_subparsers(dest="exp_cmd", required=True)
    er = esub.add_parser("run", help="İzinli deneyi çalıştır")
    er.add_argument("name", nargs="?")
    er.add_argument("--scheduled", action="store_true", help="config'deki programlı deneyler")
    er.add_argument("--param", action="append", type=_parse_param, metavar="k=v")
    er.add_argument("--force", action="store_true", help="Aynı kod+parametre daha önce çalıştıysa bile")
    er.add_argument("--until-target", action="store_true",
                    help="Bu ortamda repeat_target başarılı ölçüme ulaşana kadar tekrarla (ulaşınca atlar)")
    e.set_defaults(fn=cmd_experiment)

    h = sub.add_parser("hypothesis", help="Hipotez kayıtları")
    hsub = h.add_subparsers(dest="hyp_cmd", required=True)
    hn = hsub.add_parser("new")
    hn.add_argument("project")
    hn.add_argument("title")
    hn.add_argument("--source", action="append", metavar="URL")
    hsub.add_parser("validate")
    hi = hsub.add_parser("inputs")
    hi.add_argument("project")
    hi.add_argument("--days", type=int, default=7)
    hi.add_argument("--top", type=int, default=10)
    h.set_defaults(fn=cmd_hypothesis)

    lr = sub.add_parser("log-run", help="Workflow çalışmasını research/actions-log.jsonl'a yaz")
    lr.add_argument("--workflow", required=True)
    lr.add_argument("--status", required=True)
    lr.add_argument("--seconds", type=int, required=True)
    lr.add_argument("--url", default="")
    lr.set_defaults(fn=cmd_log_run)

    iy = sub.add_parser("istek-yeni", help="İstek dalı için istek dosyası oluştur")
    iy.add_argument("id")
    iy.add_argument("urls", nargs="+")
    iy.add_argument("--amac", default="")
    iy.set_defaults(fn=cmd_istek_yeni)
    sub.add_parser("istek-isle", help="Bekleyen istekleri indir").set_defaults(fn=cmd_istek_isle)
    sub.add_parser("competitors", help="Rakip teknolojileri ölç").set_defaults(fn=cmd_competitors)
    st = sub.add_parser("stats", help="Tekrarlı ölçüm istatistiği")
    st.add_argument("name", nargs="?")
    st.set_defaults(fn=cmd_stats)
    dc = sub.add_parser("discoveries", help="Keşif kapısı")
    dc.add_argument("--dry-run", action="store_true")
    dc.set_defaults(fn=cmd_discoveries)
    sub.add_parser("openalex-status", help="OpenAlex anahtarı ve günlük bakiye").set_defaults(fn=cmd_openalex_status)
    gp = sub.add_parser("gaps", help="Küresel boşluk madenciliği")
    gp.add_argument("--seed", action="append", metavar="KAVRAM")
    gp.add_argument("--backtest", action="store_true", help="geriye dönük test: kesime kadarki veriyle boşluk, sonra kapanma")
    gp.add_argument("--text-backtest", action="store_true",
                    help="H-C1: kardeş tabanlı metin boşluğunun geriye dönük testi (birikimli, bekleyen tohumlar)")
    gp.add_argument("--text-null", action="store_true",
                    help="H-C1 sıfır modeli: seçim kuralı + sayım gürültüsü ne kadar fark üretir (ağsız, kayıtlı veri)")
    gp.add_argument("--sims", type=int, default=2000, help="sıfır modeli benzetim sayısı")
    gp.add_argument("--cutoff", type=int, default=None, help="kesim yılı (varsayılan config: 2018)")
    gp.set_defaults(fn=cmd_gaps)
    sub.add_parser("contests", help="Ödüllü denetim yarışmaları takipçisi (Code4rena, Cantina)").set_defaults(fn=cmd_contests)
    pz = sub.add_parser("prizes", help="Ödüllü problem kataloğu (Erdős veritabanı)")
    pz.add_argument("--file", default=None, help="yerel problems.yaml (boş = indir)")
    pz.add_argument("--top", type=int, default=15)
    pz.set_defaults(fn=cmd_prizes)
    db = sub.add_parser("dashboard", help="Mobil panel verisi (dashboard.json)")
    db.add_argument("--out", default=None, help="çıktı yolu (varsayılan _site/dashboard.json)")
    db.set_defaults(fn=cmd_dashboard)
    cj = sub.add_parser("conjectures", help="Formül avı profilleri ve literatür kontrolü")
    cj.add_argument("conj_cmd", choices=["run", "check"])
    cj.add_argument("--profile", default=None, help="profil adı ya da 'all'")
    cj.add_argument("--id", default=None, help="check: deney kimliği, 'all' ya da boş (= son)")
    cj.add_argument("--force", action="store_true")
    cj.add_argument("--no-proof", action="store_true", help="Euler tipi otomatik ispatı atla (hızlı)")
    cj.set_defaults(fn=cmd_conjectures)
    lb = sub.add_parser("lbd", help="Literatür tabanlı keşif")
    lb.add_argument("lbd_cmd", choices=["fetch", "backtest", "predict"])
    lb.add_argument("-k", type=int, default=25)
    lb.set_defaults(fn=cmd_lbd)
    op = sub.add_parser("opportunities", help="Algoritma fırsatları ve deney önerileri")
    op.add_argument("--days", type=int, default=7)
    op.add_argument("--top", type=int, default=10)
    op.add_argument("--per-project", type=int, default=3)
    op.set_defaults(fn=cmd_opportunities)
    return ap


def main(argv: list[str] | None = None) -> int:
    a = build_parser().parse_args(argv)
    try:
        lab = load(Path(a.root) if a.root else None)
    except ConfigError as e:
        print(f"Ayar hatası: {e}", file=sys.stderr)
        return 2
    return a.fn(lab, a)


if __name__ == "__main__":
    raise SystemExit(main())
