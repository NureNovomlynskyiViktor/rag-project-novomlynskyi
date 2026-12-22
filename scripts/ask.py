"""Ask Witcher Codex a question using hybrid retrieval and checked generation."""
import argparse
from contextlib import redirect_stdout
import json
from pathlib import Path
import sys

from src.generation.generator import LocalGenerator
from src.generation.validation import generate_checked
from src.retrieval.hybrid import HybridSearch

ROOT = Path(__file__).resolve().parents[1]


def ask(question):
    cfg = json.loads((ROOT / "config/settings.json").read_text(encoding="utf-8-sig"))
    hits = HybridSearch(ROOT, cfg).search(question)
    result = generate_checked(LocalGenerator(cfg), question, hits)
    sources = [
        dict(number=i, chunk_id=h["chunk_id"], title=h["metadata"]["title"],
             url=h["metadata"]["source_url"], dense_rank=h["dense_rank"],
             bm25_rank=h["bm25_rank"], rrf_score=h["rrf_score"])
        for i, h in enumerate(hits, 1)
    ]
    if result["status"] == "accepted":
        n = result["source"]
        if (type(n) is not int or not 1 <= n <= len(sources)
                or sources[n-1]["chunk_id"] != result["chunk_id"]):
            raise ValueError("Inconsistent citation")
    return dict(question=question, model=cfg["generation"]["model"], sources=sources, **result)


def display(data, verbose):
    print("WITCHER CODEX - RAG | Hybrid RRF |", data["model"])
    print("Question:", data["question"])
    print("Answer:", data["answer"])
    print("Status:", data["status"], "| Attempts:", data["attempts"])
    if data["status"] == "accepted":
        cited = data["sources"][data["source"]-1]
        print(f'Source: [{cited["number"]}] {cited["title"]} | {cited["chunk_id"]}')
        print(cited["url"])
        print("Evidence:", data["quote"])
    if verbose:
        print("\nRetrieved candidates:")
        for s in data["sources"]:
            print(f'[{s["number"]}] {s["title"]} | {s["chunk_id"]} | '
                  f'Dense {s["dense_rank"] or "-"} | BM25 {s["bm25_rank"] or "-"} | '
                  f'RRF {s["rrf_score"]:.6f}')
        for reason in data["errors"]:
            print("Rejected attempt:", reason)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("question")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--verbose", action="store_true", help="Show candidates and failed attempts")
    mode.add_argument("--json", action="store_true", help="Print a single JSON object")
    args = parser.parse_args(argv)
    question = args.question.strip()
    if not question:
        parser.error("Question cannot be empty")
    try:
        with redirect_stdout(sys.stderr):
            data = ask(question)
    except Exception as exc:
        # CLI boundary: infrastructure failures must never look like abstentions.
        message = f"{type(exc).__name__}: {exc}"
        if args.json:
            print(json.dumps(dict(status="error", error=message)))
        else:
            print("Request failed:", message, file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps(data, allow_nan=False))
    else:
        display(data, args.verbose)
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    raise SystemExit(main())
