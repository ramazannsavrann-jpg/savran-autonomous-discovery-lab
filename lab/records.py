"""Ortak kayıt biçimi ve tekrar ayıklama anahtarı."""
from __future__ import annotations

import hashlib
import re
import unicodedata
from dataclasses import asdict, dataclass, field


@dataclass
class Record:
    source: str            # arxiv | crossref | github
    reliability: str       # preprint | indexed-publication | open-source-code
    title: str
    url: str
    published: str | None  # YYYY-MM-DD (kaynağın verdiği tarih)
    authors: list = field(default_factory=list)
    summary: str = ""
    doi: str | None = None
    arxiv_id: str | None = None
    query: str = ""
    projects: dict = field(default_factory=dict)  # proje_id -> puan
    meta: dict = field(default_factory=dict)      # kaynağa özgü: atıf, indirme, tür, kod adresi…

    def to_dict(self) -> dict:
        return asdict(self)


def norm_title(t: str) -> str:
    # Aksanlar atılır (é→e); ASCII dışı noktalama (—, ’) kelimeleri birleştirmesin diye boşluk olur.
    t = unicodedata.normalize("NFKD", t.replace("ı", "i").replace("İ", "I"))
    t = "".join(c if c.isascii() else ("" if unicodedata.combining(c) else " ") for c in t)
    return re.sub(r"[^a-z0-9]+", " ", t.lower()).strip()


def keys(r: Record) -> list[str]:
    """Bir kaydın tüm kimlik anahtarları. Herhangi biri eşleşirse tekrar sayılır."""
    out = []
    if r.doi:
        out.append("doi:" + r.doi.lower().strip())
    if r.arxiv_id:
        out.append("arxiv:" + re.sub(r"v\d+$", "", r.arxiv_id.lower()))
    if r.source == "github":
        out.append("gh:" + r.url.lower().rstrip("/"))
    elif r.source in ("huggingface", "feed", "zenodo", "openalex"):
        out.append("url:" + r.url.lower().rstrip("/"))
    t = norm_title(r.title)
    if len(t) >= 20:  # kısa başlıklar yanlış eşleşme üretir
        out.append("title:" + hashlib.sha1(t.encode()).hexdigest()[:16])
    return out
