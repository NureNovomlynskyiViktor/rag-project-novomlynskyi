"""Rank fusion for the title-aware Dense and BM25 retrievers."""
import math


def _positive(value, name):
    if type(value) is not int or value < 1:
        raise ValueError(f"{name} must be a positive integer")


def rrf(dense_hits, sparse_hits, *, top_k=5, rrf_k=60):
    """Fuse 1-based ranks, giving an absent chunk zero contribution."""
    _positive(top_k, "top_k")
    _positive(rrf_k, "rrf_k")
    merged = {}
    for field, hits in (("dense_rank", dense_hits), ("bm25_rank", sparse_hits)):
        for rank, hit in enumerate(hits, 1):
            key = hit["chunk_id"]
            if key not in merged:
                merged[key] = dict(chunk_id=key, text=hit["text"], metadata=hit["metadata"],
                                   dense_rank=None, bm25_rank=None, rrf_score=0.0)
            item = merged[key]
            if item[field] is not None:
                raise ValueError(f"Duplicate {field} result: {key}")
            if hit["text"] != item["text"]:
                raise ValueError(f"Conflicting chunk text for {key}. Verify the index.")
            item[field] = rank
            item["rrf_score"] += 1.0 / (rrf_k + rank)

    def order(item):
        best = min(item["dense_rank"] or math.inf, item["bm25_rank"] or math.inf)
        return -item["rrf_score"], best, item["chunk_id"]

    return sorted(merged.values(), key=order)[:top_k]


class HybridSearch:
    def __init__(self, root, settings):
        from src.embeddings.representation import settings_for
        from src.retrieval.dense import DenseSearch
        from src.retrieval.sparse import SparseSearch

        params = settings["retrieval"]
        self.dense_k = params["dense_candidates"]
        self.sparse_k = params["sparse_candidates"]
        self.rrf_k = params["rrf_k"]
        self.top_k = params["top_k"]
        self.sparse = SparseSearch(root, settings, with_title=True)
        self.size = len(self.sparse.rows)
        self.dense = DenseSearch(root, settings_for(settings, with_title=True))
        if self.dense.collection.count() != self.size:
            raise ValueError("Dense and BM25 corpus sizes differ")
        for name in ("dense_k", "sparse_k", "rrf_k", "top_k"):
            _positive(getattr(self, name), name)
        if max(self.dense_k, self.sparse_k) > self.size:
            raise ValueError("Candidate count exceeds corpus size")

    def search(self, query, top_k=None):
        limit = self.top_k if top_k is None else top_k
        _positive(limit, "top_k")
        if limit > min(self.dense_k, self.sparse_k):
            raise ValueError("Increase both candidate budgets to at least top_k")
        if not isinstance(query, str) or not query.strip():
            raise ValueError("Empty query")
        sparse = self.sparse.search(query, self.sparse_k)
        dense = self.dense.search(query, self.dense_k)
        return rrf(dense, sparse, top_k=limit, rrf_k=self.rrf_k)
