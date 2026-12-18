"""Build and verify the cleaned document and chunk exports."""

import json
from collections import Counter
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory
from shutil import copyfile
from statistics import mean, median

from .chunk import chunk_document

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


def build_chunks(documents, tokenizer, params):
    size = params["chunk_size"]
    overlap = params["chunk_overlap"]
    chunks = []
    seen = set()
    if not documents or len({d["doc_id"] for d in documents}) != len(documents):
        raise ValueError("Missing documents or duplicate document IDs")
    for doc in documents:
        parts = list(chunk_document(doc, tokenizer, size, overlap))
        if not parts or parts[0]["char_start"] != 0 or parts[-1]["char_end"] != len(doc["text"]):
            raise ValueError(f"Incomplete coverage: {doc['doc_id']}")
        for i, part in enumerate(parts):
            start = i * (size - overlap)
            length = part["token_count"]
            left, right = part["char_start"], part["char_end"]
            if (part["chunk_id"] in seen or part["chunk_index"] != i
                    or part["token_start"] != start or part["token_end"] != start + length
                    or not 0 < length <= size or (i and length <= overlap)
                    or (i < len(parts) - 1 and length != size)
                    or part["text"] != doc["text"][left:right]
                    or any(part[k] != v for k, v in doc.items() if k != "text")):
                raise ValueError(f"Invalid chunk: {part['chunk_id']}")
            seen.add(part["chunk_id"])
        chunks.extend(parts)
    return chunks


def export_corpus(documents, chunks, doc_path, chunk_path):
    if doc_path.resolve() == chunk_path.resolve():
        raise ValueError("Output paths must differ")
    for path in (doc_path, chunk_path):
        path.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=doc_path.parent) as a, TemporaryDirectory(dir=chunk_path.parent) as b:
        first = Path(a) / "documents.jsonl"
        second = Path(b) / "chunks.jsonl"
        write_documents(documents, first)
        write_documents(chunks, second)
        # Both files have passed read-back checks. Roll back a failed second rename.
        backup = Path(a) / "previous.jsonl"
        if doc_path.exists():
            copyfile(doc_path, backup)
        first.replace(doc_path)
        try:
            second.replace(chunk_path)
        except OSError:
            if backup.exists():
                backup.replace(doc_path)
            else:
                doc_path.unlink()
            raise


def main() -> None:
    from transformers import AutoTokenizer

    settings = json.loads((ROOT / "config/settings.json").read_text(encoding="utf-8-sig"))
    config = load_selection_config(ROOT / "config/selection.json")
    paths = settings["paths"]
    model = settings["embeddings"]["model"]
    try:
        tokenizer = AutoTokenizer.from_pretrained(model, local_files_only=True)
    except OSError:
        tokenizer = AutoTokenizer.from_pretrained(model)
    print("WITCHER CODEX - INGESTION PIPELINE")
    xml_path = extract_archive(ROOT / paths["raw_data"])
    documents = build_documents(xml_path, settings["corpus"], config)
    chunks = build_chunks(documents, tokenizer, settings["chunking"])
    export_corpus(documents, chunks, ROOT / paths["documents"], ROOT / paths["chunks"])
    lengths = [c["token_count"] for c in chunks]
    print("Documents:", len(documents))
    print("Chunks:", len(chunks))
    print("Unique chunk IDs:", len({c["chunk_id"] for c in chunks}))
    print("Verified overlaps:", len(chunks) - len(documents))
    print("Tokens with overlap:", sum(lengths))
    print("Min / max tokens:", min(lengths), "/", max(lengths))
    print(f"Mean tokens: {mean(lengths):.2f}")
    print("Median tokens:", median(lengths))
    for key in ("documents", "chunks"):
        path = ROOT / paths[key]
        print(f"{paths[key]}: {path.stat().st_size} bytes")
    print("Both JSONL files verified")


if __name__ == "__main__":
    main()
