"""Run lexical search without loading Chroma, Ollama or a neural model."""
import argparse
import json
import sys
import textwrap
from pathlib import Path

from src.retrieval.sparse import SparseSearch

ROOT = Path(__file__).resolve().parents[1]


def main():
    config = json.loads((ROOT / "config/settings.json").read_text(encoding="utf-8-sig"))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query")
    parser.add_argument("--top-k", type=int, default=config["retrieval"]["top_k"])
    parser.add_argument("--text-only", action="store_true")
    parser.add_argument("--full", action="store_true")
    args = parser.parse_args()
    try:
        engine = SparseSearch(ROOT, config, with_title=not args.text_only)
        hits = engine.search(args.query, args.top_k)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print("WITCHER CODEX - BM25 SEARCH")
    print("Query:", args.query)
    mode = "text" if args.text_only else "title+text"
    print(f"{len(engine.rows)} chunks | {mode} | Top-{args.top_k} | Found: {len(hits)}")
    if not hits:
        print("No lexical matches.")
    for rank, hit in enumerate(hits, 1):
        meta = hit["metadata"]
        print(f'\n{rank}. {meta["title"]} [{meta["category"]}] | '
              f'{hit["chunk_id"]} | BM25={hit["bm25_score"]:.4f}')
        print(hit["text"] if args.full else textwrap.shorten(hit["text"], 150, placeholder="..."))
        print(meta["source_url"])


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    main()
