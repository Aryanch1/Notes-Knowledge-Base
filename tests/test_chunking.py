from notes_kb.chunking import chunk_text, Chunk
import pytest

def test_empty_text_yields_no_chunks():
    assert chunk_text("", "a.txt") == []
    assert chunk_text("   \n  ", "a.txt") == []

def test_short_text_single_chunk():
    chunks = chunk_text("hello world from notes", "a.txt")
    assert len(chunks) == 1 and chunks[0].text == "hello world from notes"

def test_chunking_respects_window_and_overlap():
    text = " ".join(f"w{i}" for i in range(100))
    chunks = chunk_text(text, "a.txt", chunk_words=40, overlap_words=10)
    assert len(chunks) == 3  # starts 0, 30, 60; last covers 60..100
    assert chunks[0].text.split()[0] == "w0"
    assert chunks[1].text.split()[0] == "w30"

def test_tail_is_never_lost():
    text = " ".join(f"w{i}" for i in range(95))
    chunks = chunk_text(text, "a.txt", chunk_words=40, overlap_words=10)
    assert "w94" in chunks[-1].text

def test_citation_format():
    c = Chunk(source="notes.md", index=2, text="x")
    assert c.citation == "notes.md (chunk 3)"

def test_invalid_params_raise():
    with pytest.raises(ValueError):
        chunk_text("a b c", "a.txt", chunk_words=0)
    with pytest.raises(ValueError):
        chunk_text("a b c", "a.txt", chunk_words=10, overlap_words=10)
