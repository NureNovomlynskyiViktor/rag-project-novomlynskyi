import json
from collections import Counter
from pathlib import Path

from src.ingestion.clean import clean_text
from src.ingestion.extract import extract_archive, iter_articles
from src.ingestion.select import (
    Candidate,
    select_candidates,
    classify_article,
    extract_metadata,
    is_excluded_article,
    load_selection_config,
)


def main() -> None:
    settings = json.loads(Path("config/settings.json").read_text(encoding="utf-8"))
    config = load_selection_config(Path("config/selection.json"))
    priority = set(config["priority_titles"])
    xml = extract_archive(Path(settings["paths"]["raw_data"]))
    minimum = settings["corpus"]["min_document_length"]
    counts = Counter()
    groups = Counter()
    candidates = []
    expected = {
        "Geralt of Rivia": "character",
        "Ciri": "character",
        "Geralt of Rivia/Netflix series": "excluded",
        "Geralt of Rivia (gwent card)": "excluded",
        "Ruby dust": "excluded",
        "Family Matters": "quest",
        "Ashes of Aedirn": "quest",
        "Pavko Gale": "character",
        "Aerondight": "artifact",
        "Elder Blood": "concept",
        "Conjunction of the Spheres": "event",
    }
    observed = {}

    for article in iter_articles(xml):
        title = article.title
        counts["total"] += 1
        metadata = extract_metadata(article.text)
        if is_excluded_article(title, metadata, config):
            label = "excluded"
        else:
            label = classify_article(title, metadata, config) or "unclassified"

        if title in expected:
            observed[title] = label

        text = clean_text(article.text)
        if len(text) < minimum:
            status = "empty_or_short"
        elif label in {"excluded", "unclassified"}:
            status = label
        else:
            status = "candidate"
            groups[label] += 1
            candidates.append(Candidate(article.page_id, title, label, len(text)))

        counts[status] += 1
    print("SELECTION ANALYSIS")
    for key in ("total", "empty_or_short", "excluded", "unclassified", "candidate"):
        print(f"{key}: {counts[key]}")
    target = settings["corpus"]["target_documents"]
    if sum(config["quotas"].values()) != target:
        raise SystemExit("Quota sum differs from target_documents")
    selected = select_candidates(candidates, config)
    repeated = select_candidates(candidates[::-1], config)
    totals = Counter(x.category for x in selected)
    titles = {x.title for x in selected}
    print("\nCategory       Available  Quota  Selected")
    for key, quota in config["quotas"].items():
        print(f"{key:14} {groups[key]:9} {quota:6} {totals[key]:9}")
    print("Selected:", len(selected))
    print(f"Priority coverage: {len(priority & titles)}/{len(priority)}")
    print("Missing priority:", sorted(priority - titles))
    print("Missing main artifacts:", sorted(set(config["artifacts"]) - titles))
    print("Reserve artifacts used:", sorted(set(config["reserve_artifacts"]) & titles))
    print("Story and timeline coverage:", sorted(titles & {
        "Timeline", "The Witcher storyline", "The Witcher 2 ending"
    }))
    print("Repeatable selection:", selected == repeated)
    checks = {t: observed.get(t) for t, group in expected.items() if observed.get(t) != group}
    print("Classification mismatches:", checks)
    if checks or priority - titles or selected != repeated or len(titles) != target:
        raise SystemExit("Review the results before continuing.")


if __name__ == "__main__":
    main()
