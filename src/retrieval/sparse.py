"""In-memory BM25 search over Witcher Codex chunks."""
import json
import re
import unicodedata

import numpy as np
from rank_bm25 import BM25Okapi

from src.embeddings.representation import document_input


def tokenize(text):
    """Case-fold and ignore accents, punctuation and English possessive suffixes."""
    text = unicodedata.normalize("NFKD", text.casefold())
    text = "".join(c for c in text if not unicodedata.combining(c))
    return re.findall(r"[^\W_]+", re.sub(r"['’]s\b", "", text))


class SparseSearch:
    def __init__(self, root, settings, *, with_title=True):
        self.rows = []
        corpus = []
        seen = set()
        path = root / settings["paths"]["chunks"]
        with path.open(encoding="utf-8-sig") as stream:
            for number, line in enumerate(stream, 1):
                row = json.loads(line)
                fields = ("chunk_id", "title", "text", "category", "source_url")
                if not isinstance(row, dict) or any(
                    not isinstance(row.get(k), str) or not row[k].strip() for k in fields
                ):
                    raise ValueError(f"Invalid chunk at line {number}")
                key = row["chunk_id"]
                if key in seen:
                    raise ValueError(f"Duplicate chunk: {key}")
                seen.add(key)
                terms = tokenize(document_input(row, with_title))
                if not terms:
                    raise ValueError(f"No searchable terms for {key}")
                corpus.append(terms)
                self.rows.append(row)
        if not corpus:
            raise ValueError("Empty corpus")
        self.index = BM25Okapi(corpus)

    def search(self, query, top_k=5):
        if type(top_k) is not int or not 1 <= top_k <= len(self.rows):
            raise ValueError("top_k must be between 1 and the corpus size")
        terms = tokenize(query) if isinstance(query, str) else []
        if not terms:
            raise ValueError("Provide at least one search term")
        scores = self.index.get_scores(terms)
        if not np.isfinite(scores).all():
            raise ValueError("Invalid BM25 score")
        # Exclude non-matches, even if a matched term has zero or negative IDF.
        known = set(terms).intersection(self.index.idf)
        if not known:
            return []
        matches = (i for i, freq in enumerate(self.index.doc_freqs)
                   if not known.isdisjoint(freq))
        order = sorted(matches, key=lambda i: (-scores[i], self.rows[i]["chunk_id"]))
        hits = []
        for i in order[:top_k]:
            row = self.rows[i]
            hits.append({
                "chunk_id": row["chunk_id"],
                "text": row["text"],
                "metadata": {k: v for k, v in row.items() if k not in ("chunk_id", "text")},
                "bm25_score": float(scores[i]),
            })
        return hits
