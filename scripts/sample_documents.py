"""Prepare a reproducible sample for manual review without editing the corpus."""

import json
import random
from pathlib import Path
from tempfile import NamedTemporaryFile

from src.ingestion.select import load_selection_config


ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    settings = json.loads((ROOT / "config/settings.json").read_text(encoding="utf-8-sig"))
    seed = load_selection_config(ROOT / "config/selection.json")["seed"]
    path = ROOT / settings["paths"]["documents"]
    with path.open(encoding="utf-8") as source:
        documents = sorted(map(json.loads, source), key=lambda doc: doc["page_id"])

    if len(documents) != settings["corpus"]["target_documents"]:
        raise ValueError("Unexpected corpus size")
    if len({doc["page_id"] for doc in documents}) != len(documents):
        raise ValueError("Duplicate page IDs")

    sample = random.Random(seed).sample(documents, 10)
    print("WITCHER CODEX - MANUAL REVIEW SAMPLE")
    print(f"Corpus: {len(documents)} | Sample: {len(sample)} | Seed: {seed}")
    print(f"No. {'Title':30} {'Category':14} Characters")
    with NamedTemporaryFile(
        mode="w", prefix="witcher-review-", suffix=".md", encoding="utf-8", delete=False
    ) as review:
        review.write(f"# Witcher Codex — manual review (seed {seed})\n\n")
        for i, doc in enumerate(sample, 1):
            title, category, text = doc["title"], doc["category"], doc["text"]
            print(f"{i:2}. {title:30} {category:14} {len(text):10}")
            url = f"{doc['source_url']}?oldid={doc['revision_id']}"
            review.write(
                f"## {i}. {title}\n\n"
                f"{doc['doc_id']} | {category} | {len(text)} characters\n\n"
                f"Source revision: {url}\n\n"
                f"Review notes: \n\n"
                f"~~~~text\n{text}\n~~~~\n\n"
            )
    print(f'Open in VS Code: code "{review.name}"')


if __name__ == "__main__":
    main()
