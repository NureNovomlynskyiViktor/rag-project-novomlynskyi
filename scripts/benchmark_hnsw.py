"""Compare Chroma search budgets on isolated, title indexes."""
import json
import random
from pathlib import Path
from statistics import mean, median
from time import perf_counter_ns
from uuid import uuid4

import chromadb
import numpy as np

from src.embeddings.encoder import encode_texts, load_model
from src.embeddings.index import load_inputs, metadata
from src.retrieval.evaluation import measure

ROOT = Path(__file__).resolve().parents[1]
BUDGETS = (10, 25, 50, 100, 200)


def benchmark(rows, vectors, queries, cases):
    positions = {r["chunk_id"]: i for i, r in enumerate(rows)}
    client = chromadb.EphemeralClient()
    inputs = [q.tolist() for q in queries]
    print("HNSW | title+text | cosine | default build settings |", len(rows), "chunks |", len(cases), "queries")
    print("ef_search   R@5   R@10   MRR@10  Shared@10  mean_ms  median_ms")
    lines = ["| ef_search | Recall@5 | Recall@10 | MRR@10 | Shared@10 | Mean ms | Median ms |",
             "|---:|---:|---:|---:|---:|---:|---:|"]
    for ef in BUDGETS:
        name = "trial_" + uuid4().hex
        cfg = dict(space="cosine", ef_search=ef, ef_construction=100, max_neighbors=16)
        col = client.create_collection(name=name, embedding_function=None,
                                       configuration={"hnsw": cfg})
        try:
            if any(col.configuration["hnsw"][k] != v for k, v in cfg.items()):
                raise RuntimeError("Unexpected HNSW settings")
            for i in range(0, len(rows), 512):
                batch = rows[i:i + 512]
                col.add(ids=[r["chunk_id"] for r in batch],
                        documents=[r["text"] for r in batch],
                        metadatas=[metadata(r) for r in batch],
                        embeddings=vectors[i:i + len(batch)].tolist())
            ann, _, shared, _ = measure(col, vectors, positions, queries, cases)
            times = []
            rng = random.Random(42)
            for repeat in range(6):
                for q in rng.sample(inputs, len(inputs)):
                    start = perf_counter_ns()
                    result = col.query(query_embeddings=[q], n_results=10, include=["distances"])
                    elapsed = (perf_counter_ns() - start) / 1e6
                    if len(result["ids"][0]) != 10:
                        raise RuntimeError("Incomplete result")
                    if repeat:
                        times.append(elapsed)
            values = [str(ef), f"{ann[1]:.1%}", f"{ann[2]:.1%}", f"{ann[3]:.4f}",
                      f"{shared}/{10*len(cases)}", f"{mean(times):.3f}", f"{median(times):.3f}"]
            print(" ".join(v.rjust(n) for v, n in zip(values, (9, 6, 6, 8, 10, 8, 10))), flush=True)
            lines.append("| " + " | ".join(values) + " |")
        finally:
            client.delete_collection(name=name)
    return lines


def main():
    cfg = json.loads((ROOT / "config/settings.json").read_text(encoding="utf-8-sig"))
    with (ROOT / cfg["paths"]["eval_set"]).open(encoding="utf-8-sig") as stream:
        cases = list(map(json.loads, stream))
    if len(cases) != 25 or len({c["query_id"] for c in cases}) != 25:
        raise ValueError("Expected 25 unique queries")
    rows, vectors, _ = load_inputs(ROOT, True)
    params = cfg["embeddings"]
    model = load_model(params["model"])
    queries = np.vstack([encode_texts(model, [c["query"].strip()], params["dimension"],
                                      params["batch_size"])[0] for c in cases])
    lines = benchmark(rows, vectors, queries, cases)
    path = ROOT / "reports/lab-3/hnsw-results.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("# HNSW search budget experiment\n\n" + "\n".join(lines) + "\n", encoding="utf-8")
    print("Saved:", path.relative_to(ROOT))


if __name__ == "__main__":
    main()
