"""Komut satırı arayüzü: `python -m lab <komut>`.

Komutlar:
  validate                       yapılandırmayı doğrula
  status                         veri klasörü özeti
  research [--dry-run]           günlük arXiv taraması
  experiment list                izinli deneyleri listele
  experiment run <id|all>        izinli deney(ler)i çalıştır
  report weekly [--week W | --previous]   haftalık rapor üret
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

from lab import __version__, experiments, journal, report, research
from lab.config import ConfigError, load_config, resolve_data_dir


def _cmd_validate(args, cfg, data_dir) -> int:
    missing = [e for e in cfg.experiments if e not in experiments.REGISTRY]
    print(f"Yapılandırma geçerli: {cfg.path}")
    print(f"  bütçe: {cfg.monthly_usd} USD/ay, ücretli API: yasak")
    print(f"  sorgular: {', '.join(q.id for q in cfg.queries)}")
    print(f"  izinli deneyler: {', '.join(cfg.experiments)}")
    if missing:
        print(f"HATA: izin listesinde olup kodda olmayan deney(ler): {missing}", file=sys.stderr)
        return 1
    return 0


def _cmd_status(args, cfg, data_dir) -> int:
    entries = list(journal.read(data_dir))
    print(f"Veri klasörü: {data_dir}")
    if not entries:
        print("  henüz kayıt yok")
        return 0
    by = Counter((e.get("kind"), e.get("status")) for e in entries)
    for (kind, status), n in sorted(by.items(), key=lambda kv: (str(kv[0][0]), str(kv[0][1]))):
        print(f"  {kind:<11} {status:<9} {n}")
    last = entries[-1]
    print(f"  son kayıt: {last.get('ts')} {last.get('kind')} {last.get('id')} → {last.get('status')}")
    return 0


def _cmd_research(args, cfg, data_dir) -> int:
    out = research.run_daily(cfg, data_dir, dry_run=args.dry_run)
    if args.dry_run:
        for f in out["failures"]:
            print(f"[dry-run] {f['query']}: {f['error'].split(': ', 1)[-1]}")
        return 0
    print(f"{out['date']}: {out['new_count']} yeni makale, "
          f"{len(out['failures'])}/{len(cfg.queries)} sorgu başarısız")
    for f in out["failures"]:
        print(f"  BAŞARISIZ {f['query']}: {f['error']}", file=sys.stderr)
    # Tüm sorgular başarısızsa hata kodu döndür (workflow kırmızı görünsün).
    return 1 if len(out["failures"]) == len(cfg.queries) else 0


def _cmd_experiment(args, cfg, data_dir) -> int:
    if args.exp_action == "list":
        for spec in cfg.experiments.values():
            mark = "" if spec.id in experiments.REGISTRY else "  [KODDA YOK]"
            print(f"{spec.id:<20} {spec.timeout_seconds:>4} sn  {spec.description}{mark}")
        return 0

    ids = list(cfg.experiments) if args.id == "all" else [args.id]
    rc = 0
    for exp_id in ids:
        try:
            rec = experiments.run(cfg, exp_id, data_dir, timeout_override=args.timeout)
        except experiments.ExperimentRejected as exc:
            print(f"REDDEDİLDİ: {exc}", file=sys.stderr)
            return 2
        if rec["status"] == "ok":
            print(f"[ok] {exp_id} ({rec['wall_seconds']} sn): "
                  f"{experiments.headline(exp_id, rec['result'])}")
        else:
            rc = 1
            print(f"[{rec['status']}] {exp_id}: {rec['error'].get('error')}", file=sys.stderr)
        if args.json:
            print(json.dumps(rec, ensure_ascii=False, indent=2, default=str))
    return rc


def _cmd_report(args, cfg, data_dir) -> int:
    week = args.week or report.current_week(previous=args.previous)
    try:
        path = report.write_weekly(data_dir, week)
    except ValueError as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        return 2
    print(f"Haftalık rapor yazıldı: {path}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="savran-lab",
                                description="SAVRAN Autonomous Discovery Lab CLI")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    p.add_argument("--config", help="Yapılandırma dosyası (varsayılan: config/lab.yaml)")
    p.add_argument("--data-dir", help="Veri klasörü (varsayılan: $LAB_DATA_DIR veya ./data)")
    sub = p.add_subparsers(dest="command", required=True)

    sub.add_parser("validate", help="Yapılandırmayı doğrula").set_defaults(fn=_cmd_validate)
    sub.add_parser("status", help="Günlük özeti").set_defaults(fn=_cmd_status)

    r = sub.add_parser("research", help="Günlük arXiv taraması")
    r.add_argument("--dry-run", action="store_true", help="İstek atmadan URL'leri göster")
    r.set_defaults(fn=_cmd_research)

    e = sub.add_parser("experiment", help="Deneyler")
    esub = e.add_subparsers(dest="exp_action", required=True)
    esub.add_parser("list", help="İzinli deneyleri listele")
    er = esub.add_parser("run", help="Deney çalıştır")
    er.add_argument("id", help="Deney kimliği ya da 'all'")
    er.add_argument("--timeout", type=int, help="Süre sınırını yalnızca KISALTIR (sn)")
    er.add_argument("--json", action="store_true", help="Tam sonucu JSON olarak yazdır")
    e.set_defaults(fn=_cmd_experiment)

    rep = sub.add_parser("report", help="Raporlar")
    rsub = rep.add_subparsers(dest="report_kind", required=True)
    w = rsub.add_parser("weekly", help="Haftalık rapor")
    g = w.add_mutually_exclusive_group()
    g.add_argument("--week", help="ISO hafta, ör. 2026-W48 (varsayılan: içinde bulunulan hafta)")
    g.add_argument("--previous", action="store_true", help="Bir önceki ISO hafta")
    rep.set_defaults(fn=_cmd_report)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        cfg = load_config(args.config)
    except ConfigError as exc:
        print(f"Yapılandırma hatası:\n{exc}", file=sys.stderr)
        return 2
    data_dir: Path = resolve_data_dir(args.data_dir)
    return args.fn(args, cfg, data_dir)


if __name__ == "__main__":
    raise SystemExit(main())
