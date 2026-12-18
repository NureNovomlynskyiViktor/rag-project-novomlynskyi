from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock, patch
from uuid import uuid4

import chromadb
import numpy as np

from scripts.search import format_hit
from src.retrieval.dense import DenseSearch, open_index, retrieve


class TestRetrieval(TestCase):
    def setUp(self):
        client = chromadb.EphemeralClient()
        name = "search_" + uuid4().hex
        self.collection = client.create_collection(
            name=name, embedding_function=None, configuration={"hnsw": {"space": "cosine"}})
        self.addCleanup(client.delete_collection, name)
        self.vector = np.array([1., 0.], dtype="f")
        self.collection.add(ids=["b", "c", "a"], documents=["B", "C", "A"],
                            embeddings=[[0., 1.], [-1., 0.], [1., 0.]],
                            metadatas=[{"title": t} for t in "BCA"])

    def test_cosine_and_ranking(self):
        hits = retrieve(self.collection, self.vector, 3)
        self.assertEqual([h["chunk_id"] for h in hits], list("abc"))
        np.testing.assert_allclose([h["similarity"] for h in hits], [1, 0, -1], atol=1e-5)

    def test_top_one(self):
        hit, = retrieve(self.collection, self.vector, 1)
        self.assertEqual(hit["metadata"]["title"], "A")
        self.assertEqual(hit["text"], "A")

    def test_invalid_k(self):
        for k in (0, -1, 4):
            with self.assertRaises(ValueError):
                retrieve(self.collection, self.vector, k)

    def test_missing_index(self):
        with TemporaryDirectory() as root, self.assertRaises(FileNotFoundError):
            open_index(Path(root), {"paths": {"vector_index": "missing"}})

    def test_preview(self):
        hit = dict(metadata=dict(title="A", category="quest", source_url="https://example.org"),
                   text="word " * 100 + "END", similarity=0.5, chunk_id="a")
        self.assertNotIn("END", format_hit(1, hit))
        self.assertIn("END", format_hit(1, hit, True))

    @patch("src.retrieval.dense.open_index")
    @patch("src.retrieval.dense.load_model")
    def test_query(self, load, index):
        index.return_value = self.collection
        model = load.return_value
        model.get_embedding_dimension.return_value = 2
        model.max_seq_length = 8
        model.tokenizer.return_value = {"input_ids": [[1, 2, 3]]}
        model.encode.return_value = self.vector[None, :]
        engine = DenseSearch(Path("."), {"embeddings": dict(model="test", dimension=2, batch_size=2)})
        self.assertEqual(engine.search("demo", 1)[0]["chunk_id"], "a")
        with self.assertRaises(ValueError):
            engine.search(" ", 1)
