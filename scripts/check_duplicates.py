import json
from collections import Counter
from pathlib import Path

from src.ingestion.clean import clean_text
from src.ingestion.deduplicate import content_key, deduplicate_candidates
from src.ingestion.extract import extract_archive, iter_articles
from src.ingestion.select import (
    Candidate,
    classify_article,
    extract_metadata,
    is_excluded_article,
    load_selection_config,
    select_candidates,
)


def check_examples(config: dict) -> None:
    texts = {1: "CAFE\u0301   test", 2: "Café\ntest", 3: "Café test!"}
    items = [
        Candidate(1, "Copy", "concept", len(texts[1])),
        Candidate(2, config["priority_titles"][0], "character", len(texts[2])),
        Candidate(3, "Distinct", "concept", len(texts[3])),
    ]
    unique, pairs = deduplicate_candidates(items, texts, config)
    if pairs != [(items[0], items[1])] or set(unique) != set(items[1:]):
        raise ValueError("Synthetic duplicate check failed")


def main() -> None:
    settings = json.loads(Path("config/settings.json").read_text(encoding="utf-8-sig"))
    config = load_selection_config(Path("config/selection.json"))
    check_examples(config)
    xml = extract_archive(Path(settings["paths"]["raw_data"]))
    candidates = []
    texts = {}
    for article in iter_articles(xml):
        metadata = extract_metadata(article.text)
        if is_excluded_article(article.title, metadata, config):
            continue
        group = classify_article(article.title, metadata, config)
        if not group:
            continue
        text = clean_text(article.text)
        if len(text) < settings["corpus"]["min_document_length"]:
            continue
        texts[article.page_id] = text
        candidates.append(Candidate(article.page_id, article.title, group, len(text)))

    original = select_candidates(candidates, config)
    unique, pairs = deduplicate_candidates(candidates, texts, config)
    repeated = deduplicate_candidates(candidates[::-1], texts, config)
    selected = select_candidates(unique, config)
    titles = {item.title for item in selected}
    priority = set(config["priority_titles"])
    missing = priority - titles
    missing_artifacts = set(config["artifacts"]) - titles
    keys = {content_key(texts[item.page_id]) for item in selected}
    quotas_ok = Counter(item.category for item in selected) == config["quotas"]
    stable = repeated == (unique, pairs)
    idempotent = deduplicate_candidates(unique, texts, config) == (unique, [])

    print("WITCHER CODEX - DEDUPLICATION")
    print("Synthetic check: passed")
    print("Candidates:", len(candidates))
    print("Duplicate groups:", len({keep.page_id for _, keep in pairs}))
    print("Removed copies:", len(pairs))
    print("Unique candidates:", len(unique))
    print("Selected:", len(selected))
    print("Replacements:", len(set(selected) - set(original)))
    print("Duplicates in selection:", len(selected) - len(keys))
    print(f"Priority coverage: {len(priority & titles)}/{len(priority)}")
    print("Missing main artifacts:", sorted(missing_artifacts))
    print("Quotas satisfied:", quotas_ok)
    print("Order independent:", stable)
    print("Idempotent:", idempotent)
    for removed, kept in pairs[:10]:
        print(f"Removed {removed.title} -> kept {kept.title}")

    target = settings["corpus"]["target_documents"]
    if (missing or missing_artifacts or not all((quotas_ok, stable, idempotent))
            or len(keys) != target or len(selected) != target or len(titles) != target):
        raise SystemExit("Review selection before exporting documents.")
    print("All deduplication checks passed")


if __name__ == "__main__":
    main()
