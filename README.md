# Notes Knowledge Base

Ask questions over your own notes and documents, and get answers with source citations pointing at the exact file and chunk each fact came from.

It runs anywhere Python runs. The retrieval core has **zero dependencies**: chunking and TF-IDF search are implemented in pure Python with the standard library, so there is no embeddings service to pay for, no vector database to run, and no API key required. If you do have an LLM key, the tool can use it to compose smoother answers, and it labels which mode produced every answer.

## Who it helps

Students revising from lecture notes, researchers working through a folder of papers and memos, writers searching their own drafts, and anyone with a pile of Markdown or text files who wants to ask "where did I write about X, and what did I say?" and get a cited answer instead of a guess.

## Features

- Ingest a whole folder of `.txt` and `.md` notes in one command (PDF supported automatically when `pypdf`, `PyPDF2`, or PyMuPDF is installed; the loader interface is pluggable for other formats)
- Overlapping word-window chunking, so the end of a document is never lost and every chunk is citable
- Pure Python TF-IDF index with cosine similarity ranking
- Extractive answers built from the most relevant sentences in your own notes, each with an inline citation
- Optional LLM answers when `GEMINI_API_KEY` or `OPENAI_API_KEY` is set, with automatic fallback to extractive mode if the call fails
- Honest empty results: when your notes do not cover a question, the tool says so instead of inventing an answer
- A command line interface and a small Python library API

## Architecture

```
notes / documents (.txt, .md, .pdf)
        |
   loaders.py     format loaders, pluggable via register_loader()
        |
   chunking.py    overlapping word windows -> Chunk(source, index, text)
        |
   index.py       TF-IDF vectors (pure Python), cosine search -> SearchResult
        |
   answer.py      extractive sentence selection, or llm.py composition
        |
   Answer         text + mode label + citations (file name + chunk number)
        |
   cli.py         ingest / ask / search commands
```

Design choices worth knowing:

- **TF-IDF instead of hosted embeddings.** For personal notes (tens to thousands of chunks), TF-IDF ranking is fast, deterministic, and private: your notes never leave the machine in the default mode.
- **Citations are structural, not decorative.** Every chunk carries its source file and chunk number from ingestion through to the answer, and the test suite verifies that the citations printed match the chunks actually returned.
- **Two answer modes, always labelled.** Extractive mode quotes your own sentences. LLM mode composes an answer from the retrieved chunks only. The mode is printed with every answer.

## How to run

Requires Python 3.10 or newer. No packages to install for the core tool.

```bash
cd notes-knowledge-base

# 1. See what would be ingested
PYTHONPATH=src python3 -m notes_kb.cli ingest --notes examples/notes

# 2. Ask a question (extractive mode, no key needed)
PYTHONPATH=src python3 -m notes_kb.cli ask --notes examples/notes "What are the stages of the water cycle?" --no-llm

# 3. Ranked search without answer composition
PYTHONPATH=src python3 -m notes_kb.cli search --notes examples/notes "python dictionaries and lists"

# 4. Optional: LLM composed answers
export GEMINI_API_KEY="your key"   # or OPENAI_API_KEY
PYTHONPATH=src python3 -m notes_kb.cli ask --notes examples/notes "What happens in the Calvin cycle?"
```

Or install it as a package and use the `nkb` command:

```bash
pip install .
nkb ask --notes path/to/your/notes "your question"
```

### Library API

```python
import sys
sys.path.insert(0, "src")

from notes_kb import KnowledgeBase, answer_question

kb = KnowledgeBase()
stats = kb.ingest_folder("examples/notes")
print(stats)  # {'files': 3, 'chunks': 3, 'sources': [...]}

answer = answer_question(kb, "What does photosynthesis produce?")
print(answer.render())
```

## Real demo output

Run on the sample notes in `examples/notes/` (photosynthesis, Python basics, the water cycle):

```
$ nkb ingest --notes examples/notes
Ingested 3 file(s), 3 chunk(s).
  - photosynthesis.md
  - python-basics.txt
  - water-cycle.md

$ nkb ask --notes examples/notes "What are the stages of the water cycle?" --no-llm
Question: What are the stages of the water cycle?

Mode: extractive

# The Water Cycle The water cycle describes how water moves continuously between the Earth and the atmosphere. [water-cycle.md (chunk 1)] The main stages are evaporation, condensation, precipitation, and collection. [water-cycle.md (chunk 1)] Evaporation happens when the sun heats water in oceans, lakes, and rivers, turning it into water vapor. [water-cycle.md (chunk 1)] Transpiration releases water vapor from plants as well. [water-cycle.md (chunk 1)]

Sources:
  - water-cycle.md (chunk 1)
  - photosynthesis.md (chunk 1)

$ nkb ask --notes examples/notes "What happens in the Calvin cycle?" --no-llm
Question: What happens in the Calvin cycle?

Mode: extractive

The Calvin cycle happens in the stroma. [photosynthesis.md (chunk 1)] The Calvin cycle does not need light directly, but it depends on the products of the light reactions. [photosynthesis.md (chunk 1)]

Sources:
  - photosynthesis.md (chunk 1)
  - water-cycle.md (chunk 1)

$ nkb search --notes examples/notes "python dictionaries and lists"
[0.419] python-basics.txt (chunk 1): Python Basics Python is a high level programming language known for readable syntax. Variables are created by assignment, and Python infers the type automatical
```

## Tests

The test suite uses pytest and covers chunking (window, overlap, tail preservation, citations, invalid parameters), loaders (text, Markdown, unsupported types, the PDF no-library path, custom loader registration), the TF-IDF index (tokenization, ranking, score ordering, empty and no-match cases, folder ingestion), answering (extractive citations, citation correctness against returned chunks, honest no-match answers, mode labelling), and CLI smoke tests over the bundled examples.

```bash
python3 -m venv .venv && .venv/bin/pip install pytest
.venv/bin/python -m pytest -q
```

Real test output from the current build:

```
............................                                             [100%]
28 passed in 0.12s
```

## Project layout

```
src/notes_kb/
  chunking.py   word-window chunking and the Chunk type
  loaders.py    .txt/.md loaders, pluggable PDF loader, register_loader()
  index.py      KnowledgeBase: ingestion, TF-IDF index, ranked search
  answer.py     extractive answering, Answer type, citation rendering
  llm.py        optional LLM composition (standard library only)
  cli.py        ingest / ask / search commands
examples/notes/ three sample notes used in the demo and the CLI tests
tests/          28 pytest tests across five files
```

## Privacy

In the default extractive mode nothing leaves your machine. LLM mode sends only the retrieved chunks and your question to the configured provider. No API key is ever read from a file in this repo or written into the index.

## License

MIT License. Copyright (c) 2026 Aryanmouli Cherupalli. See [LICENSE](LICENSE).
