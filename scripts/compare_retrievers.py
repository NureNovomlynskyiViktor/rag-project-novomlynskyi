"""Compare title-aware Dense and BM25 on five illustrative questions."""
import json
from pathlib import Path

from src.embeddings.representation import settings_for
from src.retrieval.sparse import SparseSearch

ROOT = Path(__file__).resolve().parents[1]
K = 10
CASES = (
    ("Aretuza", "Where was the magical academy of Aretuza located?", "witcher-8795-0000"),
    ("Wild Hunt", "What do the people of Skellige call the Wild Hunt?", "witcher-3784-0000"),
    ("Bloody Baron", "Who did the Bloody Baron ask Geralt to find in exchange for "
                     "information about Ciri?", "witcher-20892-0000"),
    ("Wolf School", "Where was the School of the Wolf headquartered?", "witcher-9242-0000"),
    ("Aerondight", "What kind of sword is Aerondight?", "witcher-3565-0000"),
)
VARIANT = ("Aretuza", "Where was the magical academy of Aretuza situated?", CASES[0][2])


def position(hits, target):
    return next((str(i) for i, hit in enumerate(hits, 1)
                 if hit["chunk_id"] == target), "miss")


def compare(dense, sparse, size):
    lines = ["# Dense and BM25 retrieval", "",
             f"{size} chunks, title + text. Ranks in top {K} (1 is best). "
             "A miss means the specified chunk was absent. Other chunks may also answer the question.",
             "", "## Five examples", "",
             "| Question | Reference | Dense | BM25 |",
             "|---|---|---:|---:|"]
    details = []
    print("WITCHER CODEX - DENSE vs BM25")
    print(f"{size} chunks | title+text | reference rank in top {K}")
    print(f"{'Topic':<16} {'Reference':<21} {'Dense':>6} {'BM25':>6}")
    for case in (*CASES, VARIANT):
        topic, query, target = case
        if case == VARIANT:
            print("Separate check: located -> situated")
            lines.extend(["", "## Aretuza wording check (outside the five examples)", ""])
        ranks = []
        details.extend([f"### {query}", "", f"Reference: `{target}`", ""])
        for label, engine, field in (("Dense", dense, "similarity"),
                                     ("BM25", sparse, "bm25_score")):
            hits = engine.search(query, top_k=K)
            ranks.append(position(hits, target))
            details.extend([f"**{label} ({field})**", ""])
            for i, hit in enumerate(hits, 1):
                details.append(f"{i}. {hit['metadata']['title']} — "
                               f"`{hit['chunk_id']}` ({hit[field]:.4f})")
            details.append("")
        d, b = ranks
        print(f"{topic:<16} {target:<21} {d:>6} {b:>6}")
        if case == VARIANT:
            lines.append(f"{query} Dense rank: {d}. BM25 rank: {b}.")
        else:
            lines.append(f"| {query} | `{target}` | {d} | {b} |")
    return "\n".join(lines + ["", "## Ranked results", ""] + details)


def main():
    from src.retrieval.dense import DenseSearch

    config = json.loads((ROOT / "config/settings.json").read_text(encoding="utf-8-sig"))
    sparse = SparseSearch(ROOT, config, with_title=True)
    dense = DenseSearch(ROOT, settings_for(config, with_title=True))
    ids = {row["chunk_id"] for row in sparse.rows}
    targets = {case[2] for case in CASES}
    if len(ids) != dense.collection.count() or not targets <= ids:
        raise ValueError("Check corpus size and reference IDs")
    if set(dense.collection.get(ids=sorted(targets), include=["metadatas"])["ids"]) != targets:
        raise ValueError("Some reference IDs are missing from the title index")
    result = compare(dense, sparse, len(ids))
    path = ROOT / "reports/lab-4/retriever-comparison.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(result, encoding="utf-8")
    print("Saved:", path.relative_to(ROOT))


if __name__ == "__main__":
    main()
