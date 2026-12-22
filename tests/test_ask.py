"""Exercise the CLI without downloading weights or running Ollama."""
import io
import json
import unittest
from contextlib import redirect_stdout, redirect_stderr
from unittest.mock import patch

from scripts import ask


class TestAsk(unittest.TestCase):
    def setUp(self):
        def mock(name):
            p = patch.object(ask, name)
            self.addCleanup(p.stop)
            return p.start()
        mock("ROOT").__truediv__.return_value.read_text.return_value = (
            '{"generation":{"model":"test"}}')
        mock("LocalGenerator")
        mock("HybridSearch").return_value.search.return_value = [
            dict(chunk_id=str(i), metadata=dict(title=f"Article {i}", source_url=f"url{i}"),
                 dense_rank=i, bm25_rank=None, rrf_score=0.01) for i in range(1, 6)]
        self.checked = mock("generate_checked")
        self.result = dict(answer="Lake [2]", status="accepted", attempts=2,
                           source=2, chunk_id="2", quote="Near Lake", errors=["Retry"])
        self.checked.return_value = self.result

    def invoke(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = ask.main(args)
        return code, out.getvalue(), err.getvalue()

    def test_text(self):
        code, out, _ = self.invoke("Where?")
        self.assertEqual(code, 0)
        self.assertIn("Source: [2] Article 2 | 2", out)
        self.assertIn("Evidence: Near Lake", out)
        self.assertNotIn("Article 1", out)

    def test_verbose(self):
        _, out, _ = self.invoke("Where?", "--verbose")
        self.assertIn("Rejected attempt: Retry", out)
        self.assertIn("[5] Article 5", out)

    def test_json(self):
        def noisy(*args):
            print("loading")
            return self.result
        self.checked.side_effect = noisy
        code, out, err = self.invoke(" Where? ", "--json")
        self.assertEqual(code, 0)
        self.assertIn("loading", err)
        obj = json.loads(out)
        self.assertEqual(obj["question"], "Where?")
        self.assertEqual(obj["sources"][obj["source"]-1]["url"], "url2")

    def test_no_citation_on_abstention(self):
        for status in ("insufficient", "rejected"):
            self.result.update(status=status, answer="Insufficient information.",
                               quote=None, source=None, chunk_id=None)
            code, out, _ = self.invoke("Where?")
            self.assertEqual(code, 0)
            self.assertNotIn("Source:", out)
            self.assertIn(status, out)

    def test_connection_error(self):
        self.checked.side_effect = ConnectionError("Ollama offline")
        code, out, _ = self.invoke("Where?", "--json")
        self.assertEqual(code, 1)
        self.assertEqual(json.loads(out)["status"], "error")

    def test_wrong_binding(self):
        self.result["source"] = 1
        code, out, err = self.invoke("Where?")
        self.assertEqual(code, 1)
        self.assertFalse(out)
        self.assertIn("Inconsistent citation", err)

    def test_blank(self):
        with self.assertRaises(SystemExit):
            self.invoke("  ")
        self.checked.assert_not_called()
