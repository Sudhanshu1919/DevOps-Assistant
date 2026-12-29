"""Load Markdown runbooks and rank them with BM25."""
from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

_STOP = set("a an and are as at be by for from in is it of on or that the this to was with n time id addr error warn".split())


def tokens(text: str) -> list[str]:
    text = re.sub(r"([a-z])([A-Z])", r"\1 \2", text)
    return [t for t in re.findall(r"[a-z]+", text.lower()) if t not in _STOP and len(t) > 1]


@dataclass
class Runbook:
    id: str
    title: str
    body: str


def load(directory: str | Path) -> list[Runbook]:
    books = []
    for path in sorted(Path(directory).glob("*.md")):
        body = path.read_text(encoding="utf-8")
        title = next((l[2:].strip() for l in body.splitlines() if l.startswith("# ")), path.stem)
        books.append(Runbook(path.stem, title, body))
    if not books:
        raise ValueError(f"no .md runbooks in {directory}")
    return books


class Index:
    def __init__(self, books: list[Runbook], k1: float = 1.5, b: float = 0.75):
        self.books, self.k1, self.b = books, k1, b
        self.tf = [Counter(tokens(book.title + " " + book.body)) for book in books]
        self.length = [sum(tf.values()) for tf in self.tf]
        self.mean = sum(self.length) / len(books)
        df = Counter(term for tf in self.tf for term in tf)
        self.idf = {t: math.log(1 + (len(books) - n + 0.5) / (n + 0.5)) for t, n in df.items()}

    def search(self, query: str, top: int = 3, min_score: float = 2.0) -> list[tuple[float, Runbook]]:
        """An empty result means no runbook matches; callers must not guess one."""
        terms, hits = set(tokens(query)), []
        for book, tf, length in zip(self.books, self.tf, self.length):
            norm = self.k1 * (1 - self.b + self.b * length / self.mean)
            score = sum(self.idf[t] * tf[t] * (self.k1 + 1) / (tf[t] + norm) for t in terms if t in tf)
            if score >= min_score:
                hits.append((score, book))
        return sorted(hits, key=lambda h: -h[0])[:top]
