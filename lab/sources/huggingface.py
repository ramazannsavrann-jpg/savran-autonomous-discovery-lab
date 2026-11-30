"""Hugging Face Hub (modeller ve veri setleri). Ücretsiz, anahtarsız. Sorgu biçimi:
`model:<arama>` ya da `dataset:<arama>`. Model/veri İNDİRİLMEZ; yalnız kayıt (indirme, beğeni, lisans)."""
from __future__ import annotations

from lab.records import Record


def search(client, cfg: dict, query: str, limit: int) -> list[Record]:
    kind, _, q = query.partition(":")
    if kind not in ("model", "dataset") or not q:
        raise ValueError(f"huggingface sorgusu 'model:…' ya da 'dataset:…' olmalı: {query!r}")
    data = client.get_json(f"{cfg['url']}/{kind}s", {"search": q, "sort": "downloads", "direction": -1,
                                                       "limit": min(limit, 25)})
    return parse(data, kind, cfg.get("reliability", "model-hub"), query)


def parse(data: list, kind: str, reliability: str, query: str = "") -> list[Record]:
    out = []
    for it in data or []:
        rid = it.get("id") or it.get("modelId")
        if not rid:
            continue
        tags = it.get("tags") or []
        lic = next((t.split(":", 1)[1] for t in tags if t.startswith("license:")), "yok")
        url = f"https://huggingface.co/{'datasets/' if kind == 'dataset' else ''}{rid}"
        out.append(Record(
            source="huggingface", reliability=reliability, title=rid, url=url,
            published=(it.get("lastModified") or it.get("createdAt") or "")[:10] or None,
            authors=[it.get("author") or rid.split("/")[0]],
            summary=f"{kind} · {it.get('pipeline_tag') or '-'} · indirme {it.get('downloads', 0)} · "
                    f"beğeni {it.get('likes', 0)} · lisans {lic}",
            query=query,
            meta={"kind": kind, "downloads": it.get("downloads", 0), "likes": it.get("likes", 0),
                  "pipeline_tag": it.get("pipeline_tag"), "license": lic}))
    return out
