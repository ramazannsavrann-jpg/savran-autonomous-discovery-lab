"""Güvenli deney motoru.

Kurallar:
- Yalnız config/lab.yaml `experiments.allowed` listesindeki ve lab/experiments/modules/ içindeki modüller.
- Her deney ayrı süreçte (`python -I`), temizlenmiş ortam değişkenleriyle (gizli anahtar yok).
- Süre sınırı (duvar saati + CPU), bellek sınırı (RLIMIT_AS), dosya boyutu sınırı.
- Deney sürecinde ağ ve alt süreç açma kapatılır (yumuşak kum havuzu; işletim sistemi seviyesi izolasyon değildir).
- Aynı modül kodu + aynı parametre daha önce başarıyla çalıştıysa tekrar çalıştırılmaz (--force hariç).
- Başarısız deneyler silinmez: research/failed-attempts/ altına yazılır.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import platform
import subprocess
import sys
from pathlib import Path

from lab.config import Lab

MARK = "@@SAVRAN_RESULT@@"

BOOT = r'''
import json, sys, time, resource, socket, subprocess, os
root, name, params = sys.argv[1], sys.argv[2], json.loads(sys.argv[3])
sys.path.insert(0, root)
def _blocked(*a, **k):
    raise PermissionError("deney sürecinde ağ/alt süreç kapalı")
socket.socket = _blocked
socket.create_connection = _blocked
subprocess.Popen = _blocked
os.system = _blocked
for f in ("fork", "forkpty", "execv", "execve", "execvp", "spawnv", "posix_spawn"):
    if hasattr(os, f):
        setattr(os, f, _blocked)
import importlib
mod = importlib.import_module("lab.experiments.modules." + name)
t0 = time.perf_counter()
res = mod.run(params)
res["wall_seconds"] = round(time.perf_counter() - t0, 4)
res["peak_rss_mb"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1)
print("@@SAVRAN_RESULT@@" + json.dumps(res))
'''


class NotAllowed(Exception):
    pass


def module_path(lab: Lab, name: str) -> Path:
    return lab.root / "lab" / "experiments" / "modules" / f"{name}.py"


def fingerprint(lab: Lab, name: str, params: dict) -> str:
    src = module_path(lab, name).read_bytes()
    return hashlib.sha256(src + json.dumps(params, sort_keys=True).encode()).hexdigest()[:16]


def history(lab: Lab, name: str) -> list[dict]:
    p = lab.root / "research" / "results" / f"{name}.jsonl"
    if not p.exists():
        return []
    return [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]


def _limits(timeout: int, mem_mb: int):
    def apply():
        import resource
        resource.setrlimit(resource.RLIMIT_CPU, (timeout, timeout + 5))
        resource.setrlimit(resource.RLIMIT_AS, (mem_mb * 2**20, mem_mb * 2**20))
        resource.setrlimit(resource.RLIMIT_FSIZE, (10 * 2**20, 10 * 2**20))
        os.setsid()
    return apply


def run(lab: Lab, name: str, params: dict | None = None, force: bool = False,
        now: dt.datetime | None = None) -> dict:
    allowed = lab.config["experiments"]["allowed"]
    if name not in allowed:
        raise NotAllowed(f"'{name}' izinli deney listesinde yok (config/lab.yaml)")
    if not module_path(lab, name).is_file():
        raise NotAllowed(f"'{name}' modül dosyası yok")
    spec = allowed[name]
    params = {**spec.get("default_params", {}), **(params or {})}
    for k, v in params.items():
        if not isinstance(v, (int, float, str, bool)):
            raise ValueError(f"parametre {k}: yalnız sayı/metin/bool")
    fp = fingerprint(lab, name, params)
    hist = history(lab, name)
    if not force:
        # Gereksiz tekrar engellenir, ama istatistik için her ortamda `repeat_target` başarılı ölçüm toplanır.
        here = "github-actions" if os.environ.get("GITHUB_ACTIONS") else "local"
        target = int(lab.config["experiments"].get("repeat_target", 3))
        same = [h for h in hist if h["fingerprint"] == fp and h["status"] == "ok"
                and (h.get("environment") or {}).get("runner", "local") == here]
        if len(same) >= target:
            return {**same[-1], "skipped": True,
                    "reason": f"aynı kod+parametre bu ortamda {len(same)} kez başarıyla ölçüldü (hedef {target})"}

    now = now or dt.datetime.now(dt.timezone.utc)
    exp_id = f"EXP-{now:%Y%m%d-%H%M%S}-{name}"
    # Aynı saniyede ikinci çalıştırma önceki kaydın üzerine yazmasın.
    n = 2
    while (lab.root / "research" / "experiments" / f"{exp_id}.json").exists():
        exp_id = f"EXP-{now:%Y%m%d-%H%M%S}-{name}-{n}"
        n += 1
    env = {"PATH": "/usr/bin:/bin", "LANG": "C.UTF-8", "PYTHONHASHSEED": "0", "PYTHONDONTWRITEBYTECODE": "1"}
    rec = {"id": exp_id, "experiment": name, "project": spec["project"], "params": params,
           "fingerprint": fp, "started": now.isoformat(timespec="seconds"),
           "limits": {"timeout_seconds": spec["timeout_seconds"], "memory_mb": spec["memory_mb"]},
           "environment": {"python": platform.python_version(), "machine": platform.machine(),
                           "system": platform.system(), "cpus": os.cpu_count(),
                           "runner": "github-actions" if os.environ.get("GITHUB_ACTIONS") else "local"}}
    try:
        proc = subprocess.run(
            [sys.executable, "-I", "-c", BOOT, str(lab.root), name, json.dumps(params)],
            capture_output=True, text=True, timeout=spec["timeout_seconds"], env=env,
            cwd=lab.root, preexec_fn=_limits(spec["timeout_seconds"], spec["memory_mb"]))
        line = next((l for l in reversed(proc.stdout.splitlines()) if l.startswith(MARK)), None)
        if proc.returncode != 0 or line is None:
            rec.update(status="error", returncode=proc.returncode, error=(proc.stderr or "sonuç yok")[-2000:])
        else:
            res = json.loads(line[len(MARK):])
            rec.update(status="ok" if res.get("correct") else "incorrect", **res)
    except subprocess.TimeoutExpired:
        rec.update(status="timeout", error=f"{spec['timeout_seconds']} sn sınırı aşıldı")

    # Önce aynı parametreli son başarılı çalıştırmayla karşılaştır; yoksa son başarılıyla.
    oks = [h for h in hist if h["status"] == "ok"]
    prev = next((h for h in reversed(oks) if h["params"] == params), oks[-1] if oks else None)
    rec["comparison"] = compare(prev, rec) if prev and rec["status"] == "ok" else None
    _save(lab, rec)
    return rec


def compare(prev: dict, cur: dict) -> dict:
    out = {"previous_id": prev["id"], "same_params": prev["params"] == cur["params"],
           "same_fingerprint": prev["fingerprint"] == cur["fingerprint"], "delta": {}}
    for k, v in (cur.get("metrics") or {}).items():
        pv = (prev.get("metrics") or {}).get(k)
        if isinstance(v, (int, float)) and isinstance(pv, (int, float)) and pv:
            out["delta"][k] = {"previous": pv, "current": v, "change_pct": round((v - pv) / abs(pv) * 100, 2)}
    return out


def _save(lab: Lab, rec: dict) -> None:
    exp_dir = lab.root / "research" / "experiments"
    exp_dir.mkdir(parents=True, exist_ok=True)
    (exp_dir / f"{rec['id']}.json").write_text(json.dumps(rec, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    res_dir = lab.root / "research" / "results"
    res_dir.mkdir(parents=True, exist_ok=True)
    summary = {k: rec.get(k) for k in ("id", "experiment", "project", "params", "fingerprint", "started",
                                       "status", "metrics", "wall_seconds", "peak_rss_mb", "environment")}
    with (res_dir / f"{rec['experiment']}.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps(summary, ensure_ascii=False) + "\n")
    if rec["status"] != "ok":
        fd = lab.root / "research" / "failed-attempts"
        fd.mkdir(parents=True, exist_ok=True)
        (fd / f"{rec['id']}.md").write_text(
            f"# Başarısız deney: {rec['id']}\n\n- Deney: {rec['experiment']} ({rec['project']})\n"
            f"- Durum: {rec['status']}\n- Parametreler: `{json.dumps(rec['params'])}`\n"
            f"- Kod parmak izi: {rec['fingerprint']}\n\n## Hata\n\n```\n{rec.get('error') or rec.get('notes') or 'doğruluk kontrolü geçmedi'}\n```\n\n"
            "## Analiz\n\nNeden başarısız oldu, hangi yeni hipotez çıkıyor: DOLDURULACAK\n", encoding="utf-8")
