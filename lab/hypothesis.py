"""Hipotez kayıtları: şema, yeni taslak, doğrulama, inbox'tan araştırma girdisi hazırlama."""
from __future__ import annotations

import datetime as dt
import json
import re
from pathlib import Path

import yaml

from lab.config import Lab

REQUIRED = ["id", "project", "title", "status", "evidence_class", "problem", "current_method",
            "proposed_method", "rationale", "expected_advantage", "success_criterion",
            "experiment_method", "failure_modes", "algorithm", "sources", "created"]
STATUS = {"draft", "proposed", "testing", "supported", "rejected"}
# Protokol 7. madde: A kanıtlanmış · B deneyle doğrulanmış · C simülasyonla desteklenmiş ·
# D teorik olarak mümkün · E test edilmemiş fikir · F mevcut bilgiyle mümkün görünmüyor
EVIDENCE = {"A", "B", "C", "D", "E", "F"}
TODO = "DOLDURULACAK"


def _dir(lab: Lab) -> Path:
    return lab.root / "research" / "hypotheses"


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:50]


def new(lab: Lab, project: str, title: str, sources: list | None = None,
        today: dt.date | None = None) -> Path:
    if project not in lab.projects:
        raise ValueError(f"bilinmeyen proje: {project}")
    today = today or dt.date.today()
    d = _dir(lab) / project
    d.mkdir(parents=True, exist_ok=True)
    n = len(list(d.glob("H-*.yaml"))) + 1
    hid = f"H-{project}-{n:03d}"
    doc = {
        "id": hid, "project": project, "title": title, "status": "draft", "evidence_class": "E",
        "problem": TODO, "current_method": TODO, "proposed_method": TODO, "rationale": TODO,
        "expected_advantage": TODO, "success_criterion": TODO, "experiment_method": TODO,
        "failure_modes": [TODO],
        "algorithm": {"definition": TODO, "pseudocode": TODO, "prototype": None},
        "sources": sources or [], "created": today.isoformat(),
    }
    p = d / f"{hid}-{slug(title)}.yaml"
    p.write_text(yaml.safe_dump(doc, allow_unicode=True, sort_keys=False), encoding="utf-8")
    return p


def validate_doc(doc: dict, allowed_experiments: set) -> list[str]:
    errs = [f"eksik alan: {k}" for k in REQUIRED if k not in doc]
    if errs:
        return errs
    if doc["status"] not in STATUS:
        errs.append(f"geçersiz durum: {doc['status']}")
    if doc["evidence_class"] not in EVIDENCE:
        errs.append(f"geçersiz kanıt sınıfı: {doc['evidence_class']}")
    if doc["status"] != "draft":
        # Taslak dışındaki hipotezde boş alan bırakılamaz.
        for k in REQUIRED:
            v = doc[k]
            if v == TODO or (isinstance(v, list) and TODO in v):
                errs.append(f"'{k}' doldurulmamış")
        alg = doc.get("algorithm") or {}
        for k in ("definition", "pseudocode"):
            if not alg.get(k) or alg.get(k) == TODO:
                errs.append(f"algorithm.{k} doldurulmamış")
    if doc["status"] in {"supported"} and doc["evidence_class"] not in {"A", "B", "C"}:
        errs.append("'supported' için kanıt sınıfı A, B veya C olmalı")
    proto = (doc.get("algorithm") or {}).get("prototype")
    if proto and proto not in allowed_experiments:
        errs.append(f"prototip izinli deney değil: {proto}")
    return errs


def validate_all(lab: Lab) -> dict[str, list[str]]:
    allowed = set(lab.config["experiments"]["allowed"])
    out, seen = {}, set()
    for p in sorted(_dir(lab).rglob("*.yaml")):
        try:
            doc = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
        except yaml.YAMLError as e:
            out[str(p.relative_to(lab.root))] = [f"YAML hatası: {e}"]
            continue
        errs = validate_doc(doc, allowed)
        if doc.get("id") in seen:
            errs.append(f"tekrarlanan id: {doc['id']}")
        seen.add(doc.get("id"))
        if doc.get("project") and doc["project"] not in lab.projects:
            errs.append(f"bilinmeyen proje: {doc['project']}")
        if errs:
            out[str(p.relative_to(lab.root))] = errs
    return out


def inputs(lab: Lab, project: str, days: int = 7, top: int = 10, today: dt.date | None = None) -> list[dict]:
    """Son `days` gündeki inbox kayıtlarından en yüksek puanlı `top` tanesi:
    yeni hipotez için araştırma girdisi."""
    today = today or dt.date.today()
    recs = []
    for i in range(days):
        f = lab.root / "research" / "inbox" / (today - dt.timedelta(days=i)).isoformat() / f"{project}.json"
        if f.exists():
            recs += json.loads(f.read_text(encoding="utf-8"))
    recs.sort(key=lambda r: -r["projects"].get(project, 0))
    return recs[:top]
