from unittest import TestCase
from unittest.mock import Mock

from src.retrieval.hybrid import HybridSearch, rrf


def hits(keys):
    return [dict(chunk_id=k, text=k.upper(), metadata={"title": k}) for k in keys]


class TestHybrid(TestCase):
    def test_overlap(self):
        first, *rest = rrf(hits("ab"), hits("bc"))
        self.assertEqual(first["chunk_id"], "b")
        self.assertEqual((first["dense_rank"], first["bm25_rank"]), (2, 1))
        self.assertAlmostEqual(first["rrf_score"], 1/62 + 1/61)
        self.assertEqual(len(rest), 2)

    def test_missing(self):
        item, = rrf(hits("a"), [], rrf_k=9)
        self.assertIsNone(item["bm25_rank"])
        self.assertAlmostEqual(item["rrf_score"], 0.1)
        self.assertEqual(rrf([], []), [])

    def test_tie_and_limit(self):
        for x, y in [("ba", "ab"), ("ab", "ba")]:
            self.assertEqual(rrf(hits(x), hits(y), top_k=1)[0]["chunk_id"], "a")

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            rrf([], hits("aa"))

    def test_conflict(self):
        with self.assertRaises(ValueError):
            rrf(hits("a"), [dict(hits("a")[0], text="different")])

    def test_parameters(self):
        for value in (0, -1, True, 2.5):
            with self.assertRaises(ValueError):
                rrf([], [], top_k=value)
            with self.assertRaises(ValueError):
                rrf([], [], rrf_k=value)

    def test_no_mutation(self):
        data = hits("xy")
        rrf(data, hits("y"))
        self.assertEqual(data, hits("xy"))

    def test_budgets(self):
        engine = HybridSearch.__new__(HybridSearch)
        engine.dense_k, engine.sparse_k, engine.top_k, engine.rrf_k = 3, 2, 1, 60
        engine.dense, engine.sparse = Mock(), Mock()
        engine.dense.search.return_value = hits("abc")
        engine.sparse.search.return_value = hits("cb")
        self.assertEqual(len(engine.search("test")), 1)
        engine.dense.search.assert_called_once_with("test", 3)
        engine.sparse.search.assert_called_once_with("test", 2)
        with self.assertRaises(ValueError):
            engine.search("test", 4)
        with self.assertRaises(ValueError):
            engine.search(" ")
