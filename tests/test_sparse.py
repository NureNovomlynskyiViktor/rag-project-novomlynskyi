import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import numpy as np

from src.retrieval.sparse import SparseSearch, tokenize


class TestSparse(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.rows = [
            dict(chunk_id=key, title=title, category="test", source_url="https://example.org",
                 text=text)
            for key, title, text in [
                ("b", "Wolf", "Kaer Morhen"), ("a", "Wolf", "Kaer Morhen"),
                ("c", "Aretuza", "Thanedd Island"), ("d", "Hunt", "Wraiths of Mörhogg"),
                ("e", "Ciri", "Child of Destiny")
            ]
        ]

    def build(self, **kwargs):
        path = self.root / "chunks.jsonl"
        path.write_text("".join(json.dumps(r) + "\n" for r in self.rows), encoding="utf-8")
        return SparseSearch(self.root, {"paths": {"chunks": path.name}}, **kwargs)

    def test_unicode(self):
        self.assertEqual(tokenize("GERALT’S Mörhogg"), ["geralt", "morhogg"])
        self.assertEqual(self.build().search("MORHOGG")[0]["chunk_id"], "d")

    def test_title_and_original_text(self):
        hit, = self.build().search("Aretuza")
        self.assertEqual(hit["text"], "Thanedd Island")
        self.assertEqual(hit["metadata"]["title"], "Aretuza")
        self.assertGreater(hit["bm25_score"], 0)
        self.assertEqual(self.build(with_title=False).search("Aretuza"), [])

    def test_order_and_limit(self):
        search = self.build().search
        self.assertEqual([h["chunk_id"] for h in search("Kaer Morhen")], ["a", "b"])
        self.assertEqual(search("Kaer", 1)[0]["chunk_id"], "a")
        self.assertEqual(search("Wraiths of Morhogg")[0]["chunk_id"], "d")

    def test_unknown(self):
        self.assertEqual(self.build().search("zzznomatchzzz"), [])

    def test_bad_query_and_k(self):
        search = self.build().search
        for q in (" ", "...", None):
            with self.assertRaises(ValueError):
                search(q)
        for k in (0, 6, -1, True, 1.5):
            with self.assertRaises(ValueError):
                search("Wolf", k)

    def test_duplicate(self):
        self.rows.append(self.rows[0])
        with self.assertRaises(ValueError):
            self.build()

    def test_empty_and_missing(self):
        del self.rows[0]["title"]
        with self.assertRaises(ValueError):
            self.build()
        self.rows.clear()
        with self.assertRaises(ValueError):
            self.build()

    def test_nonfinite(self):
        engine = self.build()
        with patch.object(engine.index, "get_scores", return_value=np.full(5, np.nan)):
            with self.assertRaises(ValueError):
                engine.search("Wolf")
