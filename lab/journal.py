"""Yalnız-ekleme (append-only) laboratuvar günlüğü: data/journal.jsonl.

Başarılı ve başarısız her çalışma kaydedilir; başarısızlıklar haftalık
raporda ayrı bölümde gösterilir (protokol madde 8).
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

JOURNAL_NAME = "journal.jsonl"


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def journal_path(data_dir: Path) -> Path:
    return data_dir / JOURNAL_NAME


def append(data_dir: Path, kind: str, item_id: str, status: str,
           detail: dict[str, Any] | None = None, when: datetime | None = None) -> dict[str, Any]:
    if status not in {"ok", "failed", "timeout", "rejected"}:
        raise ValueError(f"Geçersiz durum: {status}")
    entry = {
        "ts": (when or utcnow()).isoformat(timespec="seconds"),
        "kind": kind,
        "id": item_id,
        "status": status,
        "detail": detail or {},
    }
    data_dir.mkdir(parents=True, exist_ok=True)
    with journal_path(data_dir).open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry, ensure_ascii=False, sort_keys=True) + "\n")
    return entry


def read(data_dir: Path) -> Iterator[dict[str, Any]]:
    p = journal_path(data_dir)
    if not p.is_file():
        return
    with p.open(encoding="utf-8") as fh:
        for line_no, line in enumerate(fh, 1):
            line = line.strip()
            if not line:
                continue
            try:
                yield json.loads(line)
            except json.JSONDecodeError:
                # Bozuk satır raporu bozmasın; ama sessizce de yutulmasın.
                yield {"ts": "", "kind": "journal", "id": f"line-{line_no}",
                       "status": "failed", "detail": {"error": "bozuk JSON satırı"}}
