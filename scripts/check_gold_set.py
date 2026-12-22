"""Validate Lab 5 labels against the original queries and the local corpus."""
from collections import Counter
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
REFUSAL = "Insufficient information."


def read_rows(path):
    with path.open(encoding="utf-8-sig") as stream:
        for number, line in enumerate(stream, 1):
            try:
                row = json.loads(line)
            except ValueError as exc:
                raise ValueError(f"{path.name}:{number}: invalid JSON") from exc
            if not isinstance(row, dict):
                raise ValueError(f"{path.name}:{number}: expected an object")
            yield row


def validate(rows, originals, chunks):
    corpus = {}
    for chunk in chunks:
        key = chunk["chunk_id"]
        if key in corpus:
            raise ValueError(f"Duplicate chunk {key}")
        corpus[key] = chunk["text"]
    base = {r["query_id"]: r for r in originals}
    seen, questions, counts = set(), set(), Counter()
    for line, row in enumerate(rows, 1):
        for field in ("query_id", "query", "category", "type", "expected_answer"):
            if not isinstance(row.get(field), str) or not row[field].strip():
                raise ValueError(f"Line {line}: invalid {field}")
        key, kind = row["query_id"], row["type"]
        question = " ".join(row["query"].casefold().split())
        if not re.fullmatch(r"q[0-9]{3}", key) or key in seen or question in questions:
            raise ValueError(f"{key}: invalid ID or duplicate query")
        seen.add(key)
        questions.add(question)
        counts[kind] += 1
        ids, quotes = row.get("relevant_chunk_ids"), row.get("evidence_quotes")
        for values in (ids, quotes):
            if not isinstance(values, list) or not all(
                isinstance(v, str) and v.strip() for v in values
            ):
                raise ValueError(f"{key}: invalid evidence format")
        if len(ids) != len(set(ids)) or len(ids) != len(quotes):
            raise ValueError(f"{key}: duplicate or unpaired evidence")
        if kind == "standard":
            old = base.get(key)
            if (not old or row["query"] != old["query"]
                    or row["category"] != old["category"]
                    or ids != [old["relevant_chunk_id"]]):
                raise ValueError(f"{key}: changed Lab 3 reference")
        elif kind == "complex":
            if len(ids) < 2:
                raise ValueError(f"{key}: multiple sources required")
        elif kind == "negative":
            if ids or row["expected_answer"] != REFUSAL:
                raise ValueError(f"{key}: invalid refusal")
        else:
            raise ValueError(f"{key}: unknown type")
        if kind != "negative" and row["expected_answer"].strip() == REFUSAL:
            raise ValueError(f"{key}: missing factual answer")
        for cid, quote in zip(ids, quotes):
            if cid not in corpus or quote not in corpus[cid]:
                raise ValueError(f"{key}: missing chunk or quote in {cid}")
    if len(base) != 25 or counts["standard"] != len(base):
        raise ValueError("Expected all 25 original questions")
    if not (30 <= len(seen) <= 40 and 5 <= counts["complex"] <= 7
            and 3 <= counts["negative"] <= 5):
        raise ValueError("Counts outside Lab 5 requirements")
    return counts, len(corpus)


def load_data():
    paths = json.loads((ROOT / "config/settings.json").read_text(
        encoding="utf-8-sig"))["paths"]
    return tuple(list(read_rows(ROOT / paths[key]))
                 for key in ("gold_set", "eval_set", "chunks"))


def main():
    rows, originals, chunks = load_data()
    counts, size = validate(rows, originals, chunks)
    print("WITCHER CODEX - GOLD SET VALIDATION")
    print(f"Corpus chunks: {size} | Unique questions: {len(rows)}")
    for kind in ("standard", "complex", "negative"):
        print(f"{kind:10} {counts[kind]}")
    print("Recall@5 queries:", counts["standard"] + counts["complex"])
    print("Evidence quotes checked:", sum(len(r["evidence_quotes"]) for r in rows))
    print("Structure, Lab 3 references and verbatim quotes: PASSED")


if __name__ == "__main__":
    main()
