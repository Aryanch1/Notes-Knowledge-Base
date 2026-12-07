"""Notes Knowledge Base: ask questions over your own notes, with citations."""
from .chunking import Chunk, chunk_text
from .index import KnowledgeBase, SearchResult
from .answer import Answer, answer_question

__all__ = ["Chunk", "chunk_text", "KnowledgeBase", "SearchResult", "Answer", "answer_question"]
__version__ = "1.0.0"
