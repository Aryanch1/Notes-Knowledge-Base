"""Command line interface.

  nkb ingest --notes examples/notes
  nkb ask    --notes examples/notes "How does photosynthesis work?"
  nkb search --notes examples/notes "photosynthesis light"
"""
from __future__ import annotations
import argparse, sys
from .index import KnowledgeBase
from .answer import answer_question


def build_kb(notes: str) -> KnowledgeBase:
    kb = KnowledgeBase()
    kb.ingest_folder(notes)
    return kb


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="nkb", description="Ask questions over your own notes, with cited answers.")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("ingest", "ask", "search"):
        p = sub.add_parser(name)
        p.add_argument("--notes", required=True, help="Folder (or single file) of .txt/.md notes")
        if name in ("ask", "search"):
            p.add_argument("query", help="Your question / search terms")
        if name == "ask":
            p.add_argument("--no-llm", action="store_true", help="Force extractive mode")
            p.add_argument("-k", type=int, default=4)
    args = parser.parse_args(argv)
    kb = build_kb(args.notes)
    if args.command == "ingest":
        print(f"Ingested {len(kb.sources)} file(s), {len(kb.chunks)} chunk(s).")
        for s in kb.sources:
            print(f"  - {s}")
        return 0
    if args.command == "search":
        results = kb.search(args.query)
        if not results:
            print("No matches found.")
            return 0
        for r in results:
            print(f"[{r.score:.3f}] {r.chunk.citation}: {r.chunk.text[:160]}")
        return 0
    ans = answer_question(kb, args.query, k=args.k, use_llm=not args.no_llm)
    print(f"Question: {args.query}\n")
    print(ans.render())
    return 0


if __name__ == "__main__":
    sys.exit(main())
