"""GitHub depo araması. Anahtarsız: dakikada 10 arama sınırı (bekleme ile uyulur).
Bulunan kod ÇALIŞTIRILMAZ; yalnız kayıt olarak saklanır."""
from __future__ import annotations

from lab.records import Record


def search(client, cfg: dict, query: str, limit: int) -> list[Record]:
    data = client.get_json(cfg["url"], {"q": query, "sort": "updated", "order": "desc",
                                        "per_page": min(limit, 30)},
                           headers={"Accept": "application/vnd.github+json"})
    return parse(data, cfg.get("reliability", "open-source-code"), query)


def parse(data: dict, reliability: str, query: str = "") -> list[Record]:
    out = []
    for it in data.get("items", []):
        desc = it.get("description") or ""
        out.append(Record(
            source="github", reliability=reliability, title=it["full_name"],
            url=it["html_url"], published=(it.get("pushed_at") or "")[:10] or None,
            authors=[(it.get("owner") or {}).get("login", "")],
            summary=f"{desc} (★{it.get('stargazers_count', 0)}, lisans: "
                    f"{(it.get('license') or {}).get('spdx_id') or 'yok'})",
            query=query))
    return out
