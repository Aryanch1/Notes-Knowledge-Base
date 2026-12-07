"""Document loaders. Text and Markdown work with the standard library only.

PDF support is pluggable: if a mainstream PDF library (pypdf, PyPDF2 or
PyMuPDF) happens to be installed it is used automatically; otherwise a
clear error explains the situation. Register a custom loader for any
extension with :func:`register_loader`.
"""
from __future__ import annotations
from pathlib import Path
from typing import Callable

Loader = Callable[[Path], str]
_LOADERS: dict[str, Loader] = {}


def register_loader(extension: str, loader: Loader) -> None:
    _LOADERS[extension.lower().lstrip(".")] = loader


def _load_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def _load_pdf(path: Path) -> str:
    try:
        from pypdf import PdfReader  # type: ignore
    except ImportError:
        try:
            from PyPDF2 import PdfReader  # type: ignore
        except ImportError:
            PdfReader = None  # type: ignore
    if PdfReader is not None:
        reader = PdfReader(str(path))
        return "\n".join((page.extract_text() or "") for page in reader.pages)
    try:
        import fitz  # PyMuPDF  # type: ignore
        doc = fitz.open(str(path))
        return "\n".join(page.get_text() for page in doc)
    except ImportError:
        raise RuntimeError(
            "PDF support needs one of: pypdf, PyPDF2, or PyMuPDF. "
            "None is installed. Install one from PyPI, or convert the PDF to .txt/.md."
        )


register_loader("txt", _load_text)
register_loader("md", _load_text)
register_loader("markdown", _load_text)
register_loader("pdf", _load_pdf)

SUPPORTED = tuple(sorted(_LOADERS))


def load_file(path: str | Path) -> str:
    p = Path(path)
    ext = p.suffix.lower().lstrip(".")
    if ext not in _LOADERS:
        raise ValueError(f"Unsupported file type '.{ext}'. Supported: {', '.join(SUPPORTED)}")
    return _LOADERS[ext](p)


def iter_documents(folder: str | Path):
    """Yield (path, text) for every supported file under *folder*, sorted by name."""
    base = Path(folder)
    if base.is_file():
        yield base, load_file(base)
        return
    for p in sorted(base.rglob("*")):
        if p.is_file() and p.suffix.lower().lstrip(".") in _LOADERS:
            yield p, load_file(p)
