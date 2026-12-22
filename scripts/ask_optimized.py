"""Experimental single-source RAG. No writes to the index or baseline reports."""
import argparse
from contextlib import redirect_stdout
import json
from pathlib import Path
import sys
from time import perf_counter

from scripts.ask import display
from src.generation.generator import LocalGenerator
from src.generation.reranked import generate_reranked
from src.retrieval.hybrid import HybridSearch

ROOT = Path(__file__).resolve().parents[1]


def ask(engine, model, question):
    start = perf_counter()
    hits = engine.search(question)
    result = generate_reranked(model, engine.dense, question, hits)
    sources = [dict(number=i, chunk_id=h["chunk_id"], title=h["metadata"]["title"],
                    url=h["metadata"]["source_url"], dense_rank=h["dense_rank"],
                    bm25_rank=h["bm25_rank"], rrf_score=h["rrf_score"])
               for i, h in enumerate(hits, 1)]
    return dict(question=question, model=model.params["model"], sources=sources,
                elapsed_s=round(perf_counter() - start, 4), **result)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("questions", nargs="+")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--json", action="store_true")
    group.add_argument("--verbose", action="store_true")
    args = parser.parse_args(argv)
    if any(not q.strip() for q in args.questions):
        parser.error("Empty question")
    try:
        with redirect_stdout(sys.stderr):
            cfg = json.loads((ROOT / "config/settings.json").read_text(encoding="utf-8-sig"))
            engine = HybridSearch(ROOT, cfg)
            model = LocalGenerator(cfg)
        for q in args.questions:
            with redirect_stdout(sys.stderr):
                data = ask(engine, model, q.strip())
            if args.json:
                print(json.dumps(data, allow_nan=False))
                continue
            print("\n[Experimental | sentence reranking]")
            display(data, args.verbose)
            if args.verbose:
                print("Factual query:", data["factual_query"])
                for i, step in enumerate(data["evidence_trace"], 1):
                    print(f"Attempt {i}: {len(step['available'])} passages available")
                    if "id" in step:
                        print(f"  Passage {step['id']} | Source [{step['source']}] | "
                              f"cosine={step['similarity']:.4f} | {step['text']}")
            print("Query time:", data["elapsed_s"], "s")
    except Exception as exc:
        print(f"{type(exc).__name__}: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    raise SystemExit(main())
