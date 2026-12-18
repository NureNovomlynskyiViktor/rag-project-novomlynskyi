"""Search the persistent Chroma index from the command line."""
import argparse
import json
from pathlib import Path
import sys
import textwrap

from src.embeddings.representation import settings_for
from src.retrieval.dense import DenseSearch

ROOT = Path(__file__).resolve().parents[1]


def format_hit(rank, hit, full=False):
    meta = hit["metadata"]
    text = hit["text"] if full else textwrap.shorten(hit["text"], width=150, placeholder="...")
    return (f'{rank}. {meta["title"]} [{meta["category"]}] | {hit["chunk_id"]} | '
            f'cosine={hit["similarity"]:.4f}\n{text}\n{meta["source_url"]}')


def main():
    config = json.loads((ROOT / "config/settings.json").read_text(encoding="utf-8-sig"))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", help="English search query")
    parser.add_argument("--top-k", type=int, default=config["retrieval"]["top_k"])
    parser.add_argument("--full", action="store_true", help="Print complete chunks")
    parser.add_argument("--with-title", action="store_true")
    args = parser.parse_args()
    config = settings_for(config, args.with_title)
    if not args.query.strip() or args.top_k < 1:
        parser.error("Provide a non-empty query and a positive --top-k")
    try:
        engine = DenseSearch(ROOT, config)
        hits = engine.search(args.query, args.top_k)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print("\nWITCHER CODEX - SEMANTIC SEARCH")
    print("Collection:", config["vector_store"]["collection"])
    print("Query:", args.query)
    print(f"Top-{len(hits)} | {engine.collection.count()} chunks | {engine.model.device}")
    for rank, hit in enumerate(hits, 1):
        print("\n" + format_hit(rank, hit, args.full))


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    main()
