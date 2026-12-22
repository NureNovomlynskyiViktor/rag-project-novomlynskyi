"""Search Witcher Codex with Dense + BM25 + reciprocal rank fusion."""
import argparse
import json
import sys
import textwrap
from pathlib import Path

from src.retrieval.hybrid import HybridSearch

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query")
    parser.add_argument("--top-k", type=int)
    parser.add_argument("--full", action="store_true")
    args = parser.parse_args()
    try:
        settings = json.loads((ROOT / "config/settings.json").read_text(encoding="utf-8-sig"))
        engine = HybridSearch(ROOT, settings)
        hits = engine.search(args.query, args.top_k)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print("WITCHER CODEX - HYBRID SEARCH")
    print("Query:", args.query)
    print(f"{engine.size} chunks | title+text | Dense@{engine.dense_k} + "
          f"BM25@{engine.sparse_k} | RRF k={engine.rrf_k} | Top-{len(hits)}")
    for i, hit in enumerate(hits, 1):
        meta = hit["metadata"]
        print(f'\n{i}. {meta["title"]} [{meta["category"]}] | {hit["chunk_id"]}')
        print(f'Dense rank: {hit["dense_rank"] or "-"} | BM25 rank: '
              f'{hit["bm25_rank"] or "-"} | RRF: {hit["rrf_score"]:.6f}')
        print(hit["text"] if args.full else textwrap.shorten(hit["text"], 135, placeholder="..."))
        print(meta["source_url"])


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    main()
