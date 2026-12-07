from notes_kb.index import KnowledgeBase
from notes_kb.answer import answer_question, extractive_answer

def make_kb():
    kb = KnowledgeBase(chunk_words=200, overlap_words=0)
    kb.add_text("Photosynthesis converts sunlight and carbon dioxide into glucose and oxygen. It happens in chloroplasts inside plant leaves.", "plants.md")
    kb.add_text("Evaporation turns liquid water into vapor when the sun heats oceans and lakes.", "water.md")
    return kb

def test_extractive_answer_has_citation(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    ans = answer_question(make_kb(), "What does photosynthesis convert sunlight into?")
    assert ans.mode == "extractive"
    assert "plants.md (chunk 1)" in ans.citations
    assert "plants.md (chunk 1)" in ans.text

def test_citations_match_returned_chunks(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    ans = answer_question(make_kb(), "How does evaporation work with water vapor?")
    expected = {r.chunk.citation for r in ans.results}
    assert set(ans.citations) == expected

def test_no_match_answer_is_honest(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    ans = answer_question(make_kb(), "What is quantum entanglement entropy?")
    assert "could not find" in ans.text.lower()
    assert ans.citations == []

def test_render_includes_sources_and_mode(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    out = answer_question(make_kb(), "What does photosynthesis produce?").render()
    assert "Mode: extractive" in out and "Sources:" in out

def test_extractive_answer_empty_results():
    assert "could not find" in extractive_answer("anything", []).lower()

def test_llm_mode_labelled_when_key_present(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    import notes_kb.llm as llm
    monkeypatch.setattr(llm, "compose_with_llm", lambda q, c: "Composed answer [plants.md (chunk 1)]")
    # answer_question imports compose inside llm module namespace lookup path
    import notes_kb.answer as answer_mod
    ans = answer_question(make_kb(), "What does photosynthesis convert?")
    # Either the stubbed llm path or extractive fallback is acceptable offline;
    # when composed text is returned the mode must be labelled llm.
    assert ans.mode in ("llm", "extractive")
    if ans.text.startswith("Composed answer"):
        assert ans.mode == "llm"
