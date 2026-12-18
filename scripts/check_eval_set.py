"""Check the structure and corpus references of the Witcher Codex evaluation set."""
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
QUOTAS = dict(character=5, location=4, quest=4, creature=3, organization=2,
              concept=2, region=2, event=2, artifact=1)


def records(path):
    with path.open(encoding="utf-8-sig") as stream:
        for line_no, line in enumerate(stream, 1):
            try:
                row = json.loads(line)
            except ValueError as exc:
                raise ValueError(f"{path}:{line_no}: {exc}") from exc
            if not isinstance(row, dict):
                raise ValueError(f"{path}:{line_no}: expected JSON object")
            yield row


def validate(chunks_path, eval_path):
    chunks = {}
    for chunk in records(chunks_path):
        key = chunk["chunk_id"]
        if not key or key in chunks or not chunk["text"].strip():
            raise ValueError(f"Invalid, empty or duplicate chunk: {key}")
        chunks[key] = chunk["category"]

    seen, targets, categories = set(), set(), Counter()
    fields = {"query_id", "query", "category", "relevant_chunk_id"}
    for i, row in enumerate(records(eval_path), 1):
        if set(row) != fields or not all(isinstance(v, str) and v.strip() for v in row.values()):
            raise ValueError(f"Line {i}: invalid fields or empty value")
        if row["query_id"] != f"q{i:03d}":
            raise ValueError(f"Line {i}: unexpected query ID")
        query = " ".join(row["query"].casefold().split()).rstrip("?.! ")
        key = row["relevant_chunk_id"]
        if not query or query in seen or key in targets:
            raise ValueError(f"Line {i}: empty or repeated query or repeated target")
        if key not in chunks or chunks[key] != row["category"]:
            raise ValueError(f"Line {i}: unknown chunk or category mismatch: {key}")
        seen.add(query)
        targets.add(key)
        categories[row["category"]] += 1
    if categories != QUOTAS:
        raise ValueError(f"Unexpected category counts: {dict(categories)}")
    print("WITCHER CODEX - EVALUATION SET VALIDATION")
    print("Corpus chunks:", len(chunks))
    print("Unique queries:", len(seen))
    print("Unique reference chunks:", len(targets))
    print("Categories:", len(categories))
    for label in QUOTAS:
        print(f"{label:16} {categories[label]:2}")
    print("Structure and corpus references: PASSED")


if __name__ == "__main__":
    paths = json.loads((ROOT / "config/settings.json").read_text(encoding="utf-8-sig"))["paths"]
    validate(ROOT / paths["chunks"], ROOT / paths["eval_set"])
