import json
import socket

import pytest
import yaml

from lab import cli, istek


def resolver(table):
    def resolve(host, port, proto=0):
        if host not in table:
            raise socket.gaierror("yok")
        return [(socket.AF_INET, socket.SOCK_STREAM, 6, "", (table[host], port))]
    return resolve


PUBLIC = resolver({"example.com": "93.184.215.14", "meta": "169.254.169.254", "local": "127.0.0.1",
                   "lan": "192.168.1.5"})


@pytest.mark.parametrize("url, msg", [
    ("http://example.com/", "yalnız https"),
    ("ftp://example.com/", "yalnız https"),
    ("https://u:p@example.com/", "kullanıcı/parola"),
    ("https://example.com:8443/", "443"),
    ("https://meta/latest/", "özel/yerel"),
    ("https://local/", "özel/yerel"),
    ("https://lan/", "özel/yerel"),
    ("https://nowhere/", "DNS"),
])
def test_check_url_rejects(url, msg):
    with pytest.raises(istek.IstekHatasi, match=msg):
        istek.check_url(url, PUBLIC)


def test_check_url_accepts_public():
    assert istek.check_url("https://example.com/a?b=1", PUBLIC)


def test_redirect_to_private_blocked():
    h = istek._SafeRedirect(PUBLIC)
    with pytest.raises(istek.IstekHatasi, match="özel/yerel"):
        h.redirect_request(None, None, 302, "Found", {}, "https://meta/")
    h.count = istek.MAX_REDIRECTS
    with pytest.raises(istek.IstekHatasi, match="yönlendirme"):
        h.redirect_request(None, None, 302, "Found", {}, "https://example.com/")


def test_real_fetch_blocked_in_tests():
    # Gerçek DNS/ağ bu süreçte engelli (conftest) → ağ isteği atılamaz.
    with pytest.raises(Exception):
        istek.fetch("https://example.com/")


def _req(root, rid, urls, **extra):
    d = root / "research" / "istek" / rid
    d.mkdir(parents=True)
    (d / "istek.yaml").write_text(yaml.safe_dump({"id": rid, "urls": urls, **extra}), encoding="utf-8")
    return d


def fake_fetch(url):
    if "fail" in url:
        raise TimeoutError("zaman aşımı")
    body = b"<html>ok</html>"
    return {"url": url, "final_url": url, "status": 200, "content_type": "text/html; charset=utf-8",
            "bytes": len(body), "truncated": False, "sha256": "x", "redirects": 0, "body": body}


def test_process_writes_results_and_is_idempotent(tmp_path):
    d = _req(tmp_path, "ornek-1", ["https://a.example/", "https://fail.example/"])
    out = istek.process(tmp_path, fetcher=fake_fetch)
    assert len(out) == 1
    res = json.loads((d / "sonuc.json").read_text())
    assert res["results"][0]["file"] == "01-a.example.html" and res["results"][0]["status"] == 200
    assert (d / "01-a.example.html").read_bytes() == b"<html>ok</html>"
    assert "TimeoutError" in res["results"][1]["error"]
    assert istek.process(tmp_path, fetcher=fake_fetch) == []  # işlenmiş istek tekrar işlenmez


@pytest.mark.parametrize("doc, msg", [
    ({"id": "baska", "urls": ["https://a/"]}, "klasör adıyla"),
    ({"id": "ok-id", "urls": []}, "urls"),
    ({"id": "ok-id", "urls": ["https://a/"] * 11}, "en çok"),
])
def test_invalid_requests_recorded(tmp_path, doc, msg):
    d = tmp_path / "research" / "istek" / "ok-id"
    d.mkdir(parents=True)
    (d / "istek.yaml").write_text(yaml.safe_dump(doc))
    (out,) = istek.process(tmp_path, fetcher=fake_fetch)
    assert msg in out["error"]
    assert msg in json.loads((d / "sonuc.json").read_text())["error"]


def test_total_size_limit(tmp_path, monkeypatch):
    monkeypatch.setattr(istek, "MAX_TOTAL_BYTES", 20)
    _req(tmp_path, "buyuk", ["https://a.example/1", "https://a.example/2", "https://a.example/3"])
    (out,) = istek.process(tmp_path, fetcher=fake_fetch)
    assert "error" not in out["results"][0] and "error" not in out["results"][1]
    assert "toplam boyut" in out["results"][2]["error"]


def test_cli_istek_yeni_and_isle(tmp_path, capsys, lab_root, monkeypatch):
    assert cli.main(["--root", str(lab_root), "istek-yeni", "deneme-1", "https://a.example/"]) == 0
    assert cli.main(["--root", str(lab_root), "istek-yeni", "deneme-1", "https://a.example/"]) == 2
    assert cli.main(["--root", str(lab_root), "istek-yeni", "deneme-2", "http://a.example/"]) == 2
    assert not (lab_root / "research/istek/deneme-2/istek.yaml").exists()
    monkeypatch.setattr(istek, "fetch", fake_fetch)
    monkeypatch.setattr(istek.process, "__defaults__", (fake_fetch, None))
    assert cli.main(["--root", str(lab_root), "istek-isle"]) == 0
    assert "[200] deneme-1" in capsys.readouterr().out
    assert cli.main(["--root", str(lab_root), "istek-isle"]) == 0
    assert "Bekleyen istek yok" in capsys.readouterr().out
