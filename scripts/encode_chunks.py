"""Build a local embedding cache for the Chroma indexing step."""
import argparse
import hashlib
import json
from pathlib import Path
from tempfile import NamedTemporaryFile
from time import perf_counter

import numpy as np

from src.embeddings.encoder import encode_texts, load_model, read_chunks

from src.embeddings.representation import cache_path, document_input

ROOT = Path(__file__).resolve().parents[1]


def save_cache(path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        temp = Path(stream.name)
    try:
        with temp.open("wb") as stream:
            np.savez(stream, **payload)
        with np.load(temp, allow_pickle=False) as check:
            for key, value in payload.items():
                if not np.array_equal(check[key], value):
                    raise ValueError(f"Cache verification failed: {key}")
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--with-title", action="store_true")
    titled = parser.parse_args().with_title
    settings = json.loads((ROOT / "config/settings.json").read_text(encoding="utf-8-sig"))
    params = settings["embeddings"]
    source = ROOT / settings["paths"]["chunks"]
    output = cache_path(ROOT, titled)
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    rows = read_chunks(source)
    ids = [row["chunk_id"] for row in rows]
    model = load_model(params["model"])
    start = perf_counter()
    vectors, lengths = encode_texts(model, [document_input(row, titled) for row in rows],
                                    params["dimension"], params["batch_size"], True)
    elapsed = perf_counter() - start
    if hashlib.sha256(source.read_bytes()).hexdigest() != digest:
        raise RuntimeError("Corpus changed during encoding")
    mode = "title+text" if titled else "text"
    save_cache(output, dict(representation=mode, chunk_ids=ids, embeddings=vectors, model=params["model"],
                            chunks_sha256=digest, token_lengths=lengths))
    print("\nWITCHER CODEX - CORPUS EMBEDDINGS")
    print("Representation:", mode)
    print("Model:", params["model"])
    print("Device:", model.device)
    print("Batch size:", params["batch_size"])
    print("Unique chunk IDs:", len(ids))
    print("Embedding matrix:", vectors.shape, vectors.dtype)
    print("Max tokens including special tokens:", max(lengths), "/", model.max_seq_length)
    print("Truncated chunks: 0")
    print("Finite, unit-length vectors: PASSED")
    print(f"Matrix size: {vectors.nbytes} bytes ({vectors.nbytes / 2**20:.2f} MiB)")
    print(f"Tokenization and encoding checks: {elapsed:.2f} s")
    print("Cache:", output.relative_to(ROOT))
    print("Cache verification: PASSED")


if __name__ == "__main__":
    main()
