"""Build the cleaned document corpus before chunking."""

import json
from collections import Counter
from pathlib import Path
from tempfile import NamedTemporaryFile

from .clean import clean_text
from .deduplicate import deduplicate_candidates
from .extract import extract_archive, iter_articles
from .select import (
    Candidate,
    classify_article,
    extract_metadata,
    is_excluded_article,
    load_selection_config,
    select_candidates,
)


ROOT = Path(__file__).resolve().parents[2]


def build_documents(xml_path: Path, corpus: dict, config: dict) -> list[dict]:
    target = corpus["target_documents"]
    if sum(config["quotas"].values()) != target:
        raise ValueError("Category quotas do not match target_documents")

    candidates = []
    texts = {}
    sources = {}
    for article in iter_articles(xml_path):
        meta = extract_metadata(article.text)
        if is_excluded_article(article.title, meta, config):
            continue
        category = classify_article(article.title, meta, config)
        if category is None:
            continue
        text = clean_text(article.text)
        if len(text) < corpus["min_document_length"]:
            continue
        page_id = article.page_id
        candidates.append(Candidate(page_id, article.title, category, len(text)))
        texts[page_id] = text
        sources[page_id] = (article.revision_id, article.source_url)

    unique, duplicates = deduplicate_candidates(candidates, texts, config)
    selected = select_candidates(unique, config)
    titles = {item.title for item in selected}
    missing = set(config["priority_titles"]) - titles
    if missing:
        raise ValueError(f"Missing priority articles: {sorted(missing)}")
    if len(selected) != target or len(titles) != target:
        raise ValueError("Unexpected document count or duplicate titles")
    if Counter(item.category for item in selected) != config["quotas"]:
        raise ValueError("Review category quotas before exporting")

    print("Candidates:", len(candidates))
    print("Duplicates removed:", len(duplicates))
    print("Priority articles:", len(config["priority_titles"]))
    documents = []
    for item in selected:
        revision_id, url = sources[item.page_id]
        documents.append({
            "doc_id": f"witcher-{item.page_id}",
            "page_id": item.page_id,
            "revision_id": revision_id,
            "title": item.title,
            "category": item.category,
            "source_url": url,
            "text": texts[item.page_id],
        })
    return documents


def write_documents(documents: list[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    # Replace the previous export only after verifying every JSONL record.
    with NamedTemporaryFile(
        mode="w", encoding="utf-8", newline="\n", dir=path.parent, delete=False
    ) as output:
        temporary = Path(output.name)
        try:
            for document in documents:
                output.write(json.dumps(document, ensure_ascii=False) + "\n")
        except BaseException:
            output.close()
            temporary.unlink(missing_ok=True)
            raise
    try:
        with temporary.open(encoding="utf-8") as saved:
            for line, expected in zip(saved, documents, strict=True):
                if json.loads(line) != expected:
                    raise ValueError("JSONL verification failed")
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def main() -> None:
    settings = json.loads((ROOT / "config/settings.json").read_text(encoding="utf-8-sig"))
    config = load_selection_config(ROOT / "config/selection.json")
    paths = settings["paths"]
    xml_path = extract_archive(ROOT / paths["raw_data"])
    destination = ROOT / paths["documents"]
    print("WITCHER CODEX - DOCUMENT EXPORT")
    documents = build_documents(xml_path, settings["corpus"], config)
    write_documents(documents, destination)
    print("Documents:", len(documents))
    print("Unique IDs:", len({doc["doc_id"] for doc in documents}))
    print("Shortest document:", min(len(doc["text"]) for doc in documents))
    print("Total characters:", sum(len(doc["text"]) for doc in documents))
    print("File size (bytes):", destination.stat().st_size)
    print("Output:", paths["documents"])
    print("JSONL verification passed")


if __name__ == "__main__":
    main()
