"""Compare Dense, BM25 and RRF using one pair of candidate lists per query."""
import json
from pathlib import Path

from src.retrieval.evaluation import metrics, rank
from src.retrieval.hybrid import HybridSearch, rrf

ROOT = Path(__file__).resolve().parents[1]
METHODS = ("Dense", "BM25", "Hybrid")


def evaluate(engine, cases):
    if min(engine.dense_k, engine.sparse_k) < 10:
        raise ValueError("Both candidate budgets must support Recall@10")
    ids = {row["chunk_id"] for row in engine.sparse.rows}
    targets = {c["relevant_chunk_id"] for c in cases}
    if not cases or not targets <= ids:
        raise ValueError("Empty set or reference missing from corpus")
    if len({c["query_id"] for c in cases}) != len(cases):
        raise ValueError("Duplicate query IDs")
    indexed = engine.dense.collection.get(ids=sorted(targets), include=["metadatas"])
    if set(indexed["ids"]) != targets:
        raise ValueError("Missing reference in Chroma")
    rows = {}
    for case in cases:
        query, target = case["query"], case["relevant_chunk_id"]
        dense = engine.dense.search(query, engine.dense_k)
        sparse = engine.sparse.search(query, engine.sparse_k)
        hybrid = rrf(dense, sparse, top_k=10, rrf_k=engine.rrf_k)
        rows[case["query_id"]] = tuple(
            rank([h["chunk_id"] for h in hits[:10]], target)
            for hits in (dense, sparse, hybrid)
        )
    return rows


def report(engine, rows):
    info = (f"{len(rows)} queries | {engine.size} chunks | title+text | "
            f"Dense@{engine.dense_k} + BM25@{engine.sparse_k} | RRF k={engine.rrf_k}")
    print("WITCHER CODEX - RETRIEVAL EVALUATION")
    print(info)
    print("Method        R@1     R@5    R@10   MRR@10")
    lines = ["# Retrieval evaluation", "", info.replace(" | ", ", "), "",
             "One reference per query. All metrics use prefixes of the same candidate lists.",
             "", "| Method | Recall@1 | Recall@5 | Recall@10 | MRR@10 |",
             "|---|---:|---:|---:|---:|"]
    for i, method in enumerate(METHODS):
        a, b, c, m = metrics([v[i] for v in rows.values()])
        print(f"{method:<10}{a:7.1%}{b:8.1%}{c:8.1%}{m:9.4f}")
        lines.append(f"| {method} | {a:.1%} | {b:.1%} | {c:.1%} | {m:.4f} |")
    lines.append("")
    for i, method in enumerate(METHODS[:2]):
        for gained in (True, False):
            changes = [q for q, v in rows.items()
                       if (0 < v[2] <= 5) == gained and (0 < v[i] <= 5) != gained]
            label = "gains" if gained else "losses"
            message = f"Hybrid vs {method} @5 {label}: " + (", ".join(changes) or "-")
            print(message)
            lines.append("- " + message)
    lines.extend(["", "## Reference ranks (dash = outside top 10)", "",
                  "| Query | Dense | BM25 | Hybrid |", "|---|---:|---:|---:|"])
    for qid, ranks in rows.items():
        lines.append("| " + qid + " | " + " | ".join(str(r or "-") for r in ranks) + " |")
    return "\n".join(lines) + "\n"


def main():
    cfg = json.loads((ROOT / "config/settings.json").read_text(encoding="utf-8-sig"))
    path = ROOT / cfg["paths"]["eval_set"]
    cases = [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines()
             if line.strip()]
    engine = HybridSearch(ROOT, cfg)
    result = report(engine, evaluate(engine, cases))
    out = ROOT / "reports/lab-4/retrieval-results.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(result, encoding="utf-8")
    print("Saved:", out.relative_to(ROOT))


if __name__ == "__main__":
    main()
