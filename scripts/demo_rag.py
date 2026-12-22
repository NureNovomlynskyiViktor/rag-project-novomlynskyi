"""Record seven Lab 4 demonstrations with the same retrieval and validation as ask."""
import argparse
from collections import Counter
import json
from pathlib import Path
import sys

from src.generation.generator import LocalGenerator
from src.generation.validation import generate_checked
from src.retrieval.hybrid import HybridSearch

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "reports/lab-4/rag-examples.md"
CASES = (
    ("Aretuza", "Where was the magical academy of Aretuza located?"),
    ("Bloody Baron", "Who did the Bloody Baron ask Geralt to find in exchange for information about Ciri?"),
    ("Wild Hunt name", "What do the people of Skellige call the Wild Hunt?"),
    ("Wild Hunt leader", "Who was the leader of the Wild Hunt?"),
    ("Wolf School", "Where was the School of the Wolf headquartered?"),
    ("Aerondight", "What kind of sword is Aerondight?"),
    ("Ukraine", "What is the capital of Ukraine?"),
)


def cell(value):
    return " ".join(str(value).split()).replace("|", "&#124;")


def run(engine, model, cases=CASES):
    settings = (f"{engine.size} chunks | Dense@{engine.dense_k} + BM25@{engine.sparse_k} | "
                f"RRF k={engine.rrf_k} | Top-{engine.top_k} | {model.params['model']}")
    print("WITCHER CODEX - RAG EXAMPLES")
    print(settings)
    print("Topic             Dense  BM25  RRF  Status         Attempts  Cited chunk")
    rows = ["# End-to-end RAG examples", "", settings, "",
            "Ranks refer to the cited chunk. A dash means no citation or no rank "
            "within that retriever's candidate budget. Status is the pipeline decision, "
            "not an independent correctness score.", "",
            "| Topic | Dense | BM25 | RRF rank | Status | Attempts | Final answer |",
            "|---|---:|---:|---:|---|---:|---|"]
    details = []
    counts = Counter()
    for i, (topic, question) in enumerate(cases, 1):
        hits = engine.search(question)
        result = generate_checked(model, question, hits)
        n = result["source"]
        status = result["status"]
        counts[status] += 1
        dense = sparse = "-"
        if status == "accepted":
            if type(n) is not int or not 1 <= n <= len(hits):
                raise ValueError(f"Invalid citation for {topic}")
            hit = hits[n-1]
            if hit["chunk_id"] != result["chunk_id"]:
                raise ValueError(f"Wrong chunk for {topic}")
            dense, sparse = hit["dense_rank"] or "-", hit["bm25_rank"] or "-"
        elif status not in ("insufficient", "rejected") or n is not None:
            raise ValueError(f"Unexpected status or citation for {topic}")
        attempts = result["attempts"]
        answer = cell(result["answer"])
        print(f"{topic:17} {dense:>5} {sparse:>5} {n or '-':>4}  {status:14} "
              f"{attempts:>5}     {result['chunk_id'] or '-'}", flush=True)
        rows.append(f"| {topic} | {dense} | {sparse} | {n or '-'} | {status} | {attempts} | {answer} |")
        details.extend(["", f"## {i}. {question}", "", f"**Answer** {answer}", ""])
        if n:
            details.extend([f"**Evidence [{n}]** {cell(result['quote'])}", ""])
        for error in result["errors"]:
            details.extend([f"Rejected attempt — {cell(error)}", ""])
        details.extend(["| Rank | Title | Chunk ID | Dense | BM25 | RRF score |",
                        "|---:|---|---|---:|---:|---:|"])
        for j, h in enumerate(hits, 1):
            meta = h["metadata"]
            details.append(f"| {j} | [{cell(meta['title'])}](<{meta['source_url']}>) | "
                           f"{h['chunk_id']} | {h['dense_rank'] or '-'} | "
                           f"{h['bm25_rank'] or '-'} | {h['rrf_score']:.6f} |")
    print(" | ".join(f"{s}: {counts[s]}" for s in ("accepted", "insufficient", "rejected")))
    return "\n".join(rows + details) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replace", action="store_true", help="Replace an existing report")
    args = parser.parse_args()
    if OUTPUT.exists() and not args.replace:
        parser.error(f"{OUTPUT.name} already exists. Use --replace to refresh it.")
    cfg = json.loads((ROOT / "config/settings.json").read_text(encoding="utf-8-sig"))
    report = run(HybridSearch(ROOT, cfg), LocalGenerator(cfg))
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT.open("w" if args.replace else "x", encoding="utf-8", newline="\n") as f:
        f.write(report)
    print("Saved:", OUTPUT.relative_to(ROOT))


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    main()
