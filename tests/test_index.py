from notes_kb.index import KnowledgeBase, tokenize

def make_kb():
    kb = KnowledgeBase(chunk_words=200, overlap_words=0)
    kb.add_text("Photosynthesis converts sunlight and carbon dioxide into glucose and oxygen in plant leaves.", "plants.md")
    kb.add_text("Python lists are ordered collections and dictionaries store key value pairs.", "python.txt")
    kb.add_text("The water cycle includes evaporation condensation and precipitation stages.", "water.md")
    return kb

def test_tokenize_drops_stopwords():
    toks = tokenize("The cat is on the mat")
    assert "the" not in toks and "cat" in toks and "mat" in toks

def test_ingest_counts_chunks_and_sources():
    kb = make_kb()
    assert len(kb.chunks) == 3
    assert set(kb.sources) == {"plants.md", "python.txt", "water.md"}

def test_retrieval_ranks_relevant_first():
    kb = make_kb()
    results = kb.search("how does photosynthesis use sunlight carbon dioxide")
    assert results and results[0].chunk.source == "plants.md"

def test_retrieval_other_topic():
    kb = make_kb()
    results = kb.search("python dictionaries key value pairs")
    assert results and results[0].chunk.source == "python.txt"

def test_search_scores_descending():
    kb = make_kb()
    results = kb.search("water evaporation precipitation cycle")
    scores = [r.score for r in results]
    assert scores == sorted(scores, reverse=True)
    assert all(0 < s <= 1.0 for s in scores)

def test_search_no_match_returns_empty():
    kb = make_kb()
    assert kb.search("quantum chromodynamics lattice gauge") == []

def test_search_empty_kb_and_bad_k():
    assert KnowledgeBase().search("anything") == []
    assert make_kb().search("plants", k=0) == []

def test_ingest_folder(tmp_path):
    (tmp_path / "a.md").write_text("# Alpha\nAlpha topic covers apples and orchards in detail.")
    (tmp_path / "b.txt").write_text("Beta topic covers bridges and beams in detail.")
    (tmp_path / "skip.bin").write_bytes(b"\x00\x01")
    kb = KnowledgeBase()
    stats = kb.ingest_folder(tmp_path)
    assert stats["files"] == 2 and stats["chunks"] >= 2
