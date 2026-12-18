"""Evaluate both persistent collections with identical query embeddings."""
import json

import numpy as np

from pathlib import Path

from src.retrieval.evaluation import measure
from src.embeddings.encoder import encode_texts, load_model
from src.embeddings.index import load_inputs
from src.embeddings.representation import settings_for
from src.retrieval.dense import open_index


ROOT = Path(__file__).resolve().parents[1]


def main():
    cfg = json.loads((ROOT / "config/settings.json").read_text(encoding="utf-8-sig"))
    with (ROOT / cfg["paths"]["eval_set"]).open(encoding="utf-8-sig") as stream:
        cases = list(map(json.loads, stream))
    if len(cases) != 25 or len({c["query_id"] for c in cases}) != 25:
        raise ValueError("Expected 25 distinct queries")
    params = cfg["embeddings"]
    model = load_model(params["model"])
    args = params["dimension"], params["batch_size"]
    queries = np.vstack([encode_texts(model, [c["query"].strip()], *args)[0] for c in cases])
    results = []
    for mode in (False, True):
        rows, vectors, name = load_inputs(ROOT, mode)
        positions = {r["chunk_id"]: i for i, r in enumerate(rows)}
        collection = open_index(ROOT, settings_for(cfg, mode))
        ann, exact, common, ranks = measure(collection, vectors, positions, queries, cases)
        results.append((name, ann, exact, common, ranks))
    print("WITCHER CODEX - PERSISTENT INDEX EVALUATION")
    print(f"{len(cases)} queries | {len(rows)} chunks | cosine | one reference per query")
    print("Collection             R@1     R@5    R@10   MRR@10  Shared@10")
    for name, ann, exact, common, _ in results:
        a, b, c, d = exact
        print(f"{(name + '*'):20} {a:6.1%} {b:7.1%} {c:7.1%} {d:8.4f}          -")
        a, b, c, d = ann
        print(f"{name:20} {a:6.1%} {b:7.1%} {c:7.1%} {d:8.4f} {common:6}/{10*len(cases)}")
    print("* exact search over cached vectors | unmarked rows: persistent HNSW")
    for k in (5, 10):
        missing = [c["query_id"] for c, r in zip(cases, results[1][-1][k], strict=True) if not r]
        print(f"Title index misses @{k}:", ", ".join(missing) or "-")


if __name__ == "__main__":
    main()
