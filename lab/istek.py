"""İstek dalı yöntemi: bu ortamdan erişilemeyen bir sayfayı GitHub Actions'a indirtmek.

Akış:
  1. Claude `istek/<ad>` dalına yalnız `research/istek/<id>/istek.yaml` ekler ve iter.
  2. `.github/workflows/istek.yml` bu dalda çalışır: `python -m lab istek-isle`.
  3. Her URL güvenli biçimde indirilir; gövde + `sonuc.json` aynı klasöre yazılır,
     `scripts/commit_data.sh` ile aynı dala commit'lenir.
  4. Claude dalı çeker ve sonucu okur. İstek dalları `main`'e birleştirilmez.

Güvenlik: yalnız https GET; özel/yerel IP'ler (ör. 169.254.169.254) engellenir, yönlendirmelerde
de denetlenir; URL başına boyut ve süre sınırı; indirilen içerik ÇALIŞTIRILMAZ, yalnız kaydedilir.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import ipaddress
import json
import re
import socket
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Callable

import yaml

ISTEK_DIR = Path("research") / "istek"
MAX_URLS = 10
MAX_BYTES = 5 * 2**20          # URL başına 5 MB
MAX_TOTAL_BYTES = 20 * 2**20   # istek başına 20 MB
TIMEOUT = 25
MAX_REDIRECTS = 5
UA = "SAVRAN-Discovery-Lab-istek/0.1"
ID_RE = re.compile(r"^[a-z0-9][a-z0-9._-]{2,63}$")


class IstekHatasi(ValueError):
    pass


def check_host(host: str, resolve: Callable = socket.getaddrinfo) -> None:
    """Ana bilgisayar yalnız herkese açık IP'lere çözülmeli (SSRF koruması)."""
    if not host:
        raise IstekHatasi("ana bilgisayar yok")
    try:
        infos = resolve(host, 443, proto=socket.IPPROTO_TCP)
    except socket.gaierror as e:
        raise IstekHatasi(f"DNS çözülemedi: {host} ({e})") from e
    for info in infos:
        ip = ipaddress.ip_address(info[4][0])
        if not ip.is_global:
            raise IstekHatasi(f"özel/yerel adrese izin yok: {host} → {ip}")


def check_url(url: str, resolve: Callable = socket.getaddrinfo) -> str:
    u = urllib.parse.urlsplit(url)
    if u.scheme != "https":
        raise IstekHatasi(f"yalnız https: {url}")
    if u.username or u.password:
        raise IstekHatasi("URL içinde kullanıcı/parola olamaz")
    if u.port not in (None, 443):
        raise IstekHatasi(f"yalnız 443 portu: {url}")
    check_host(u.hostname or "", resolve)
    return url


class _SafeRedirect(urllib.request.HTTPRedirectHandler):
    def __init__(self, resolve):
        super().__init__()
        self.resolve = resolve
        self.count = 0

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        self.count += 1
        if self.count > MAX_REDIRECTS:
            raise IstekHatasi(f"{MAX_REDIRECTS} yönlendirmeden fazla")
        check_url(newurl, self.resolve)  # her yönlendirme hedefi yeniden denetlenir
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch(url: str, resolve: Callable = socket.getaddrinfo, opener_factory=None) -> dict:
    """Bir URL'yi indirir. Dönen sözlükte `body` (bytes) ve üst bilgiler vardır."""
    check_url(url, resolve)
    handler = _SafeRedirect(resolve)
    opener = (opener_factory or urllib.request.build_opener)(handler)
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    try:
        with opener.open(req, timeout=TIMEOUT) as r:
            body = r.read(MAX_BYTES + 1)
            status, final, ctype = r.status, r.geturl(), r.headers.get("Content-Type", "")
    except urllib.error.HTTPError as e:
        body = e.read(MAX_BYTES + 1) if e.fp else b""
        status, final, ctype = e.code, e.geturl() or url, e.headers.get("Content-Type", "") if e.headers else ""
    truncated = len(body) > MAX_BYTES
    body = body[:MAX_BYTES]
    return {"url": url, "final_url": final, "status": status, "content_type": ctype,
            "bytes": len(body), "truncated": truncated, "sha256": hashlib.sha256(body).hexdigest(),
            "redirects": handler.count, "body": body}


def load_request(path: Path) -> dict:
    doc = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    if not isinstance(doc, dict):
        raise IstekHatasi("istek.yaml sözlük olmalı")
    rid = str(doc.get("id", ""))
    if not ID_RE.match(rid) or rid != path.parent.name:
        raise IstekHatasi(f"id klasör adıyla aynı ve [a-z0-9._-] olmalı: {rid!r} / {path.parent.name!r}")
    urls = doc.get("urls")
    if not isinstance(urls, list) or not urls or not all(isinstance(u, str) for u in urls):
        raise IstekHatasi("urls boş olmayan metin listesi olmalı")
    if len(urls) > MAX_URLS:
        raise IstekHatasi(f"en çok {MAX_URLS} URL")
    return {"id": rid, "urls": urls, "amac": str(doc.get("amac", ""))}


def _fname(i: int, url: str, ctype: str) -> str:
    host = re.sub(r"[^a-z0-9.-]", "_", (urllib.parse.urlsplit(url).hostname or "x").lower())[:40]
    ext = {"text/html": ".html", "application/json": ".json", "application/pdf": ".pdf",
           "text/plain": ".txt", "application/xml": ".xml", "text/xml": ".xml",
           "application/atom+xml": ".xml", "text/csv": ".csv"}.get(ctype.split(";")[0].strip().lower(), ".bin")
    return f"{i:02d}-{host}{ext}"


def process(root: Path, fetcher: Callable[[str], dict] = fetch,
            now: dt.datetime | None = None) -> list[dict]:
    """İşlenmemiş (sonuc.json'u olmayan) tüm istekleri işler. Her istek için özet döndürür."""
    now = now or dt.datetime.now(dt.timezone.utc)
    out = []
    for req_file in sorted((root / ISTEK_DIR).glob("*/istek.yaml")):
        d = req_file.parent
        if (d / "sonuc.json").exists():
            continue
        summary = {"id": d.name, "processed_utc": now.isoformat(timespec="seconds"), "results": []}
        try:
            req = load_request(req_file)
        except (IstekHatasi, yaml.YAMLError) as e:
            summary["error"] = str(e)
            (d / "sonuc.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            out.append(summary)
            continue
        total = 0
        for i, url in enumerate(req["urls"], 1):
            entry = {"url": url}
            if total >= MAX_TOTAL_BYTES:
                entry["error"] = "istek başına toplam boyut sınırı doldu"
            else:
                try:
                    r = fetcher(url)
                    body = r.pop("body")
                    total += len(body)
                    name = _fname(i, r["final_url"], r["content_type"])
                    (d / name).write_bytes(body)
                    entry.update(r, file=name)
                except Exception as e:  # bir URL'nin hatası diğerlerini durdurmaz
                    entry["error"] = f"{type(e).__name__}: {e}"[:400]
            summary["results"].append(entry)
        (d / "sonuc.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        out.append(summary)
    return out
