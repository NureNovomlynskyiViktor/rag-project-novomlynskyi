from pathlib import Path
from unittest import TestCase

from src.embeddings.representation import cache_path, document_input, settings_for
from src.retrieval.evaluation import metrics, rank


class TestRepresentation(TestCase):
    def test_input(self):
        row = {"title": "Ciri", "text": "Some text"}
        self.assertEqual(document_input(row, True), "Ciri\nSome text")
        self.assertEqual(document_input(row, False), "Some text")

    def test_missing_title(self):
        with self.assertRaises(ValueError):
            document_input({"chunk_id": "a", "text": "text"}, True)

    def test_isolation(self):
        cfg = {"paths": {"vector_index": "data/index/chroma/"},
               "vector_store": {"collection": "witcher_codex"}}
        alt = settings_for(cfg, True)
        self.assertEqual(alt["paths"]["vector_index"], "data/index/chroma_title")
        self.assertEqual(alt["vector_store"]["collection"], "witcher_codex_title")
        self.assertEqual(cfg["vector_store"]["collection"], "witcher_codex")
        self.assertNotEqual(cache_path(Path("."), True), cache_path(Path("."), False))

    def test_metrics(self):
        self.assertEqual(rank([1, 3], 2), 0)
        self.assertEqual(rank([1, 3], 3), 2)
        scores = metrics([1, 5, 10, 11, 0])
        self.assertEqual(scores[:3], (0.2, 0.4, 0.6))
        self.assertAlmostEqual(scores[3], 0.26)
