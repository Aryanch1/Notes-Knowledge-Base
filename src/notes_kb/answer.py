"""Answer composition: extractive by default, LLM when a key is configured."""
from __future__ import annotations
import re
from dataclasses import dataclass, field
from .index import KnowledgeBase, SearchResult, tokenize


@dataclass
class Answer:
    question: str
    text: str
    mode: str  # "extractive" or "llm"
    results: list[SearchResult] = field(default_factory=list)

    @property
    def citations(self) -> list[str]:
        seen: list[str] = []
        for r in self.results:
            if r.chunk.citation not in seen:
                seen.append(r.chunk.citation)
        return seen

    def render(self) -> str:
        lines = [f"Mode: {self.mode}", "", self.text, ""]
        if self.citations:
            lines.append("Sources:")
            lines += [f"  - {c}" for c in self.citations]
        return "\n".join(lines)


def _sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+", text.replace("\n", " "))
    return [p.strip() for p in parts if len(p.strip()) > 15]


def extractive_answer(question: str, results: list[SearchResult], max_sentences: int = 4) -> str:
    if not results:
        return "I could not find anything in your notes that answers that question."
    qterms = set(tokenize(question))
    picked, used = [], set()
    # Lead with the best-matching chunk; only supplement from weaker
    # chunks when the best one yields fewer than two relevant sentences.
    for r in results:
        scored: list[tuple[float, str]] = []
        for s in _sentences(r.chunk.text):
            overlap = len(qterms & set(tokenize(s)))
            if overlap > 0:
                scored.append((overlap + r.score, s))
        scored.sort(key=lambda x: x[0], reverse=True)
        for _, s in scored:
            if s in used:
                continue
            used.add(s)
            picked.append(f"{s} [{r.chunk.citation}]")
            if len(picked) >= max_sentences:
                break
        if len(picked) >= 2 or len(picked) >= max_sentences:
            break
    return " ".join(picked) if picked else results[0].chunk.text


def answer_question(kb: KnowledgeBase, question: str, k: int = 4, use_llm: bool = True) -> Answer:
    results = kb.search(question, k=k)
    if not results:
        return Answer(question=question, text="I could not find anything in your notes that answers that question.", mode="extractive", results=[])
    if use_llm:
        from .llm import compose_with_llm, llm_available
        if llm_available():
            context = "\n\n".join(f"[{r.chunk.citation}] {r.chunk.text}" for r in results)
            composed = compose_with_llm(question, context)
            if composed:
                return Answer(question=question, text=composed, mode="llm", results=results)
    return Answer(question=question, text=extractive_answer(question, results), mode="extractive", results=results)
