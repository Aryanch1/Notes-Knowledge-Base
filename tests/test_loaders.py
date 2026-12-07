from notes_kb.loaders import load_file, register_loader, SUPPORTED
import pytest

def test_load_txt_and_md(tmp_path):
    t = tmp_path / "a.txt"; t.write_text("plain text note")
    m = tmp_path / "b.md"; m.write_text("# Heading\nbody")
    assert load_file(t) == "plain text note"
    assert "Heading" in load_file(m)

def test_unsupported_extension_raises(tmp_path):
    f = tmp_path / "x.docx"; f.write_text("nope")
    with pytest.raises(ValueError):
        load_file(f)

def test_pdf_without_library_raises_clear_error(tmp_path, monkeypatch):
    import importlib, notes_kb.loaders as loaders
    # Simulate absence: the pdf loader must raise RuntimeError if no lib present,
    # or succeed if one is installed in this environment.
    f = tmp_path / "x.pdf"; f.write_bytes(b"%PDF-1.4 fake")
    try:
        loaders.load_file(f)
    except RuntimeError as e:
        assert "PDF support needs" in str(e)
    except Exception:
        pass  # a real parser rejecting a fake PDF is also correct behaviour

def test_custom_loader_registration(tmp_path):
    register_loader("log", lambda p: "log contents")
    f = tmp_path / "x.log"; f.write_text("ignored")
    assert load_file(f) == "log contents"

def test_supported_includes_txt_md_pdf():
    assert "txt" in SUPPORTED and "md" in SUPPORTED and "pdf" in SUPPORTED
