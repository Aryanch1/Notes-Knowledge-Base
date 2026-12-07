"""Text chunking: split a document into overlapping, citable chunks."""
from __future__ import annotations
from dataclasses import dataclass


@dataclass
class Chunk:
    source: str        # file name the chunk came from
    index: int         # 0-based chunk number inside that source
    text: str

    @property
    def citation(self) -> str:
        return f"{self.source} (chunk {self.index + 1})"


def chunk_text(text: str, source: str, chunk_words: int = 120, overlap_words: int = 30) -> list[Chunk]:
    """Split *text* into word-window chunks with overlap.

    Empty / whitespace-only input returns no chunks. The final partial
    window is kept so the tail of a document is never lost.
    """
    if chunk_words <= 0:
        raise ValueError("chunk_words must be positive")
    if overlap_words < 0 or overlap_words >= chunk_words:
        raise ValueError("overlap_words must be >= 0 and < chunk_words")
    words = text.split()
    if not words:
        return []
    step = chunk_words - overlap_words
    chunks: list[Chunk] = []
    start = 0
    idx = 0
    while start < len(words):
        window = words[start:start + chunk_words]
        chunks.append(Chunk(source=source, index=idx, text=" ".join(window)))
        idx += 1
        if start + chunk_words >= len(words):
            break
        start += step
    return chunks
