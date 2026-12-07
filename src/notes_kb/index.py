"""Pure-Python TF-IDF index: no embeddings service, no API key, runs anywhere."""
from __future__ import annotations
import math, re
from collections import Counter
from dataclasses import dataclass
from .chunking import Chunk, chunk_text
from .loaders import iter_documents

_TOKEN = re.compile(r"[a-z0-9]+")
STOPWORDS = frozenset("a an the is are was were be been of to in on for and or with as at by from it its this that these those i you he she we they my your his her our their do does did what which who whom when where why how can could should would will shall may might not no yes if then than so such into about over under between".split())


def tokenize(text: str) -> list[str]:
    return [t for t in _TOKEN.findall(text.lower()) if t not in STOPWORDS and len(t) > 1]


@dataclass
class SearchResult:
    chunk: Chunk
    score: float


class KnowledgeBase:
    def __init__(self, chunk_words: int = 120, overlap_words: int = 30):
        self.chunk_words = chunk_words
        self.overlap_words = overlap_words
        self.chunks: list[Chunk] = []
        self._idf: dict[str, float] = {}
        self._vectors: list[dict[str, float]] = []
        self._sources: list[str] = []

    # -- ingestion -------------------------------------------------------
    def add_text(self, text: str, source: str) -> int:
        new = chunk_text(text, source, self.chunk_words, self.overlap_words)
        self.chunks.extend(new)
        if source not in self._sources:
            self._sources.append(source)
        self._rebuild()
        return len(new)

    def add_file(self, path) -> int:
        from .loaders import load_file
        from pathlib import Path
        return self.add_text(load_file(path), Path(path).name)

    def ingest_folder(self, folder) -> dict:
        total = 0
        files = 0
        for path, text in iter_documents(folder):
            total += self.add_text(text, path.name)
            files += 1
        return {"files": files, "chunks": total, "sources": list(self._sources)}

    @property
    def sources(self) -> list[str]:
        return list(self._sources)

    # -- TF-IDF ----------------------------------------------------------
    def _rebuild(self) -> None:
        n = len(self.chunks)
        df: Counter = Counter()
        counts = []
        for c in self.chunks:
            tc = Counter(tokenize(c.text))
            counts.append(tc)
            for term in tc:
                df[term] += 1
        self._idf = {t: math.log((1 + n) / (1 + d)) + 1.0 for t, d in df.items()}
        self._vectors = []
        for tc in counts:
            total = sum(tc.values()) or 1
            self._vectors.append({t: (c / total) * self._idf.get(t, 1.0) for t, c in tc.items()})

    def _query_vector(self, query: str) -> dict[str, float]:
        tc = Counter(tokenize(query))
        total = sum(tc.values()) or 1
        return {t: (c / total) * self._idf.get(t, 1.0) for t, c in tc.items() if t in self._idf}

    @staticmethod
    def _cosine(a: dict, b: dict) -> float:
        if not a or not b:
            return 0.0
        dot = sum(v * b.get(t, 0.0) for t, v in a.items())
        na = math.sqrt(sum(v * v for v in a.values()))
        nb = math.sqrt(sum(v * v for v in b.values()))
        return dot / (na * nb) if na and nb else 0.0

    def search(self, query: str, k: int = 4) -> list[SearchResult]:
        if not self.chunks or k <= 0:
            return []
        qv = self._query_vector(query)
        scored = [SearchResult(chunk=c, score=self._cosine(qv, v)) for c, v in zip(self.chunks, self._vectors)]
        scored = [r for r in scored if r.score > 0]
        scored.sort(key=lambda r: r.score, reverse=True)
        return scored[:k]
