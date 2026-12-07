from notes_kb.cli import main
from pathlib import Path

NOTES = Path(__file__).parent.parent / "examples" / "notes"

def test_cli_ingest(capsys):
    assert main(["ingest", "--notes", str(NOTES)]) == 0
    out = capsys.readouterr().out
    assert "3 file(s)" in out and "photosynthesis.md" in out

def test_cli_ask_extractive(capsys, monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    assert main(["ask", "--notes", str(NOTES), "How does photosynthesis work?", "--no-llm"]) == 0
    out = capsys.readouterr().out
    assert "Mode: extractive" in out and "photosynthesis.md" in out

def test_cli_search(capsys):
    assert main(["search", "--notes", str(NOTES), "water cycle evaporation"]) == 0
    out = capsys.readouterr().out
    assert "water-cycle.md" in out
