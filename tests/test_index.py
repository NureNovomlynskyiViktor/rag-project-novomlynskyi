import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

import numpy as np
import chromadb

from src.embeddings.index import build, load_inputs, verify


class TestIndex(TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        (self.root / "config").mkdir()
        (self.root / "data/index").mkdir(parents=True)
        config = {"paths": {"chunks": "rows.jsonl"},
                  "embeddings": {"model": "demo", "dimension": 2},
                  "vector_store": {"collection": "test_index", "type": "chroma", "metric": "cosine"}}
        (self.root / "config/settings.json").write_text(json.dumps(config), encoding="utf8")
        rows = [{"chunk_id": key, "text": key, "page_id": i} for i, key in enumerate(["b", "a"])]
        path = self.root / "rows.jsonl"
        path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf8")
        self.cache = dict(embeddings=np.eye(2, dtype="f"), chunk_ids=["b", "a"],
                          chunks_sha256=hashlib.sha256(path.read_bytes()).hexdigest(), model="demo")

    def load(self, **changes):
        np.savez(self.root / "data/index/embeddings.npz", **(self.cache | changes))
        return load_inputs(self.root)

    def test_hash(self):
        with self.assertRaisesRegex(ValueError, "SHA256"):
            self.load(chunks_sha256="invalid")

    def test_order(self):
        with self.assertRaisesRegex(ValueError, "order"):
            self.load(chunk_ids=["a", "b"])

    def test_model(self):
        with self.assertRaisesRegex(ValueError, "model"):
            self.load(model="other")

    def test_vectors(self):
        for matrix in [np.eye(3, dtype="f"), np.eye(2), np.zeros((2, 2), dtype="f"),
                       np.full((2, 2), np.nan, dtype="f")]:
            with self.assertRaises(ValueError):
                self.load(embeddings=matrix)

    def test_chroma_roundtrip_and_mismatch(self):
        rows, vectors, name = self.load()
        client = chromadb.EphemeralClient()
        import uuid
        name += uuid.uuid4().hex
        build(client, name, rows, vectors)
        self.addCleanup(client.delete_collection, name)
        verify(client, name, rows, vectors)
        rows[0]["page_id"] = 42
        with self.assertRaisesRegex(ValueError, "mismatch"):
            verify(client, name, rows, vectors)
