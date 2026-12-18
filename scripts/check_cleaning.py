import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from time import perf_counter

from src.ingestion.clean import clean_text
from src.ingestion.extract import extract_archive, iter_articles


PATTERNS = {
    "wiki_links": re.compile(r"\[\[|\]\]"),
    "wiki_templates": re.compile(r"\{\{|\}\}"),
    "html_tags": re.compile(r"</?[a-zA-Z][^>\n]*>"),
    "html_entities": re.compile(r"&(?:\w+|#\d+|#x[\da-fA-F]+);"),
    "wiki_tables": re.compile(r"\{\||\|\}"),
    "external_urls": re.compile(r"https?://", re.IGNORECASE),
    "double_spaces": re.compile(r" {2,}"),
    "excessive_newlines": re.compile(r"\n{3,}"),
}


def main() -> None:
    start = perf_counter()

    settings = json.loads(
        Path("config/settings.json").read_text(encoding="utf-8")
    )

    raw_dir = Path(settings["paths"]["raw_data"])
    min_length = settings["corpus"]["min_document_length"]

    xml_path = extract_archive(raw_dir)

    stats = Counter()
    issues = Counter()
    examples = defaultdict(list)
    errors = []

    print("WITCHER CODEX - CLEANING ANALYSIS")
    print("=" * 55)

    for article in iter_articles(xml_path):
        stats["total"] += 1

        if stats["total"] % 1000 == 0:
            print(f"Processed: {stats['total']} articles")

        try:
            cleaned = clean_text(article.text)
        except Exception as error:
            stats["errors"] += 1

            if len(errors) < 10:
                errors.append(
                    (article.title, type(error).__name__, str(error))
                )
            continue

        stats["raw_chars"] += len(article.text)
        stats["clean_chars"] += len(cleaned)

        if not cleaned:
            stats["empty"] += 1
            continue

        if len(cleaned) < min_length:
            stats["short"] += 1
            continue

        stats["eligible"] += 1
        stats["eligible_chars"] += len(cleaned)
        stats["words"] += len(cleaned.split())

        has_issue = False

        for name, pattern in PATTERNS.items():
            match = pattern.search(cleaned)

            if match:
                issues[name] += 1
                has_issue = True

                if len(examples[name]) < 10:
                    left = max(0, match.start() - 40)
                    right = min(len(cleaned), match.end() + 40)

                    fragment = cleaned[left:right].replace("\n", " ")

                    examples[name].append(
                        (article.title, fragment)
                    )

        if has_issue:
            stats["with_issues"] += 1

    elapsed = perf_counter() - start

    reduction = (
        (1 - stats["clean_chars"] / stats["raw_chars"]) * 100
        if stats["raw_chars"]
        else 0
    )

    average_length = (
        stats["eligible_chars"] / stats["eligible"]
        if stats["eligible"]
        else 0
    )

    print()
    print("CORPUS STATISTICS")
    print("=" * 55)
    print("Total articles:", stats["total"])
    print("Processing errors:", stats["errors"])
    print("Empty articles:", stats["empty"])
    print(f"Articles under {min_length} characters:", stats["short"])
    print("Eligible articles:", stats["eligible"])
    print("Raw characters:", stats["raw_chars"])
    print("Clean characters:", stats["clean_chars"])
    print("Eligible words:", stats["words"])
    print(f"Average article length: {average_length:.2f}")
    print(f"Character reduction: {reduction:.2f}%")
    print(f"Execution time: {elapsed:.2f} seconds")

    print()
    print("RESIDUAL MARKUP ANALYSIS")
    print("=" * 55)

    for name in PATTERNS:
        print(f"{name}: {issues[name]}")

    print("Articles with potential issues:", stats["with_issues"])

    if examples:
        print()
        print("ISSUE EXAMPLES")
        print("=" * 55)

        for name, items in examples.items():
            print(f"\n{name}:")

            for title, fragment in items:
                print(f"  {title}: {fragment}")

    if errors:
        print()
        print("PROCESSING ERRORS")
        print("=" * 55)

        for title, error_type, message in errors:
            print(f"{title}: {error_type}: {message}")

    print()
    print("Analysis completed")


if __name__ == "__main__":
    main()