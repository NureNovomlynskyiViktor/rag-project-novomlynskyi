"""Diagnostic CLI for independent subquestion retrieval. No report writes."""
import argparse
from contextlib import redirect_stdout
import json
from pathlib import Path
import sys
from time import perf_counter

from src.generation.decomposed import ask_c
from src.generation.generator import LocalGenerator
from src.retrieval.hybrid import HybridSearch

ROOT = Path(__file__).resolve().parents[1]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("questions", nargs="+")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--verbose", action="store_true")
    group.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    cfg = json.loads((ROOT / "config/settings.json").read_text(encoding="utf-8-sig"))
    with redirect_stdout(sys.stderr):
        engine, model = HybridSearch(ROOT, cfg), LocalGenerator(cfg)
    for question in args.questions:
        start = perf_counter()
        with redirect_stdout(sys.stderr):
            row = ask_c(engine, model, question)
        row["elapsed_s"] = round(perf_counter()-start, 3)
        if args.json:
            for part in row["parts"]:
                part.pop("trace")
            print(json.dumps(row, allow_nan=False))
            continue
        print("\nQuestion:", question)
        print("Answer:", row["answer"])
        print("Status:", row["status"], "| Time:", row["elapsed_s"], "s")
        for claim in row["claims"]:
            source = row["sources"][claim["source"]-1]
            print(f"[{source['number']}] {source['title']} | {source['chunk_id']} | {source['url']}")
            print("Evidence:", claim["quote"])
        if args.verbose:
            for part in row["parts"]:
                print("Part:", part["question"])
                print("Retrieved:", ", ".join(part["retrieved"]))
                print("Debug only, unverified:", json.dumps(part["trace"], ensure_ascii=False))
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    raise SystemExit(main())
