"""Reference ranks and retrieval quality for one relevant chunk per query."""
import numpy as np

from src.retrieval.dense import retrieve


def rank(order, target):
    return next((i for i, key in enumerate(order, 1) if key == target), 0)


def metrics(ranks):
    n = len(ranks)
    return (*[sum(0 < r <= k for r in ranks) / n for k in (1, 5, 10)],
            sum(1 / r for r in ranks if 0 < r <= 10) / n)


def measure(collection, vectors, positions, queries, cases):
    ranks = {5: [], 10: []}
    exact = []
    shared = 0
    if collection.count() != len(positions):
        raise ValueError("Unexpected index size")
    for case, q in zip(cases, queries, strict=True):
        target = positions[case["relevant_chunk_id"]]
        scores = vectors @ q
        full = np.argsort(-scores, kind="stable")
        exact.append(rank(full, target))
        for k in ranks:
            hits = retrieve(collection, q, k)
            ids = [positions[h["chunk_id"]] for h in hits]
            if any(abs(scores[i] - h["similarity"]) > 1e-4
                   for i, h in zip(ids, hits, strict=True)):
                raise ValueError("Cosine score mismatch")
            ranks[k].append(rank(ids, target))
            if k == 10:
                shared += len(set(ids).intersection(full[:10]))
    ann = (*metrics(ranks[5])[:2], *metrics(ranks[10])[2:])
    return ann, metrics(exact), shared, ranks
