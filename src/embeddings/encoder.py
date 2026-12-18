"""Encode text without silent truncation and validate normalized vectors."""
from pathlib import Path
import json

import numpy as np


def load_model(name):
    import torch
    from sentence_transformers import SentenceTransformer

    device = "cuda" if torch.cuda.is_available() else "cpu"
    return SentenceTransformer(name, device=device)


def read_chunks(path: Path):
    rows = []
    seen = set()
    with path.open(encoding="utf-8-sig") as stream:
        for number, line in enumerate(stream, 1):
            row = json.loads(line)
            key = row["chunk_id"]
            if not isinstance(key, str) or not key.strip() or key in seen:
                raise ValueError(f"Invalid or duplicate chunk ID at line {number}")
            if not isinstance(row["text"], str) or not row["text"].strip():
                raise ValueError(f"Empty text for {key}")
            seen.add(key)
            rows.append(row)
    if not rows:
        raise ValueError("Empty corpus")
    return rows


def encode_texts(model, texts, dimension, batch_size, progress=False):
    if not texts or batch_size < 1 or dimension < 1:
        raise ValueError("Invalid input or encoder settings")
    if model.get_embedding_dimension() != dimension:
        raise ValueError("Model dimension differs from settings")
    if any(not isinstance(t, str) or not t.strip() for t in texts):
        raise ValueError("Empty text")
    lengths = []
    for start in range(0, len(texts), batch_size):
        batch = texts[start:start + batch_size]
        ids = model.tokenizer(batch, add_special_tokens=True, padding=False,
                              truncation=False)["input_ids"]
        lengths.extend(map(len, ids))
    if len(lengths) != len(texts):
        raise ValueError("Unexpected tokenizer output")
    for i, length in enumerate(lengths):
        if length > model.max_seq_length:
            raise ValueError(f"Row {i + 1}: {length} tokens exceed {model.max_seq_length}")
    vectors = model.encode(texts, batch_size=batch_size, normalize_embeddings=True,
                           convert_to_numpy=True, show_progress_bar=progress)
    if vectors.shape != (len(texts), dimension) or vectors.dtype != np.float32:
        raise ValueError("Invalid embedding shape or dtype")
    if not np.isfinite(vectors).all():
        raise ValueError("Non-finite embeddings")
    if not np.allclose(np.linalg.norm(vectors, axis=1), 1.0, atol=1e-5, rtol=0):
        raise ValueError("Embeddings must have unit length")
    return vectors, lengths
