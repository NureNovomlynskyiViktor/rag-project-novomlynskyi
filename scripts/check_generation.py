"""Run repeatable, evidence-checked generation against the local index."""
import argparse
import json
from pathlib import Path

from src.generation.generator import LocalGenerator
from src.generation.validation import generate_checked
from src.retrieval.hybrid import HybridSearch

ROOT = Path(__file__).resolve().parents[1]
CASES = [
    "Where was the magical academy of Aretuza located?",
    "What do the people of Skellige call the Wild Hunt?",
    "Who did the Bloody Baron ask Geralt to find in exchange for information about Ciri?",
    "What is the capital of Australia?",
    "What is the capital of Ukraine?",
    "What is the population of Kharkiv?",
    "Who was Gerring of Kharkiv?",
    "Which witcher school did Gerring of Kharkiv belong to?",
]


def main():
    from httpx import HTTPError
    from ollama import ResponseError
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("queries", nargs="*", default=CASES)
    parser.add_argument("--sources", action="store_true")
    args = parser.parse_args()
    cfg = json.loads((ROOT / "config/settings.json").read_text(encoding="utf-8-sig"))
    search, model = HybridSearch(ROOT, cfg), LocalGenerator(cfg)
    print("WITCHER CODEX - EVIDENCE CHECK")
    print("Hybrid RRF |", cfg["generation"]["model"])
    for question in args.queries:
        print("\nQuestion:", question)
        hits = search.search(question)
        if args.sources:
            for i, hit in enumerate(hits, 1):
                print(f'[{i}] {hit["metadata"]["title"]} | {hit["chunk_id"]}')
        try:
            result = generate_checked(model, question, hits)
        except (ConnectionError, HTTPError, ResponseError) as exc:
            parser.exit(1, f"Ollama request failed: {exc}\n")
        print("Answer:", result["answer"])
        print("Status:", result["status"], "| Attempts:", result["attempts"])
        if result["quote"]:
            print("Evidence:", result["chunk_id"], "|", result["quote"])
        for reason in result["errors"]:
            print("Rejected attempt:", reason)


if __name__ == "__main__":
    main()
