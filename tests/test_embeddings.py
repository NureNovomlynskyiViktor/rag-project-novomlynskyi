import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock

import numpy as np

from scripts.encode_chunks import save_cache
from src.embeddings.encoder import encode_texts, read_chunks


class TestEncoder(TestCase):
    def setUp(self):
        self.model = Mock(max_seq_length=4)
        self.model.get_embedding_dimension.return_value = 2
        self.model.tokenizer.side_effect = lambda batch, **kw: {
            "input_ids": [[0, *text.split(), 1] for text in batch]
        }
        self.model.encode.return_value = np.eye(2, dtype=np.float32)

    def test_batch_and_limit(self):
        vectors, lengths = encode_texts(self.model, ["one two", "three"], 2, 1)
        self.assertEqual(lengths, [4, 3])
        self.assertEqual(self.model.tokenizer.call_count, 2)
        self.assertTrue(self.model.encode.call_args.kwargs["normalize_embeddings"])
        self.assertEqual(vectors.shape, (2, 2))

    def test_overflow(self):
        with self.assertRaisesRegex(ValueError, "Row 2"):
            encode_texts(self.model, ["one", "one two three"], 2, 2)
        self.model.encode.assert_not_called()

    def test_bad_input(self):
        for args in [([], 2, 1), ([" "], 2, 1), (["a"], 3, 1), (["a"], 2, 0)]:
            with self.assertRaises(ValueError):
                encode_texts(self.model, *args)

    def test_invalid_embeddings(self):
        for bad in [np.eye(2), np.eye(3, dtype="f"), np.zeros((2, 2), dtype="f"),
                    np.full((2, 2), np.nan, dtype="f")]:
            self.model.encode.return_value = bad
            with self.assertRaises(ValueError):
                encode_texts(self.model, ["a", "b"], 2, 2)

    def test_duplicate_chunk(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "input.jsonl"
            path.write_text((json.dumps({"chunk_id": "x", "text": "a"}) + "\n") * 2)
            with self.assertRaises(ValueError):
                read_chunks(path)

    def test_cache_order(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "cache.npz"
            save_cache(path, dict(chunk_ids=["b", "a"], embeddings=np.eye(2)))
            with np.load(path, allow_pickle=False) as data:
                self.assertEqual(data["chunk_ids"].tolist(), ["b", "a"])
                self.assertEqual(data["embeddings"][1].tolist(), [0, 1])
