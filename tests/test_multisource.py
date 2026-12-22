"""Deterministic tests for B using fictional evidence and a simulated chat client."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

import numpy as np

from scripts import ask_b
from src.generation.generator import LocalGenerator
from src.generation.multisource import candidates, citations_ok, generate_b

Q = "Which rivers cross the cities of Cala and Tora?"
PAIR = [{"ids": [1, 2]}, {"claim_1": "Orin crosses Cala.", "claim_2": "Vela crosses Tora."},
        {"claim_1": "grounded", "claim_2": "grounded", "coverage": "full"}]


class TestMultiSource(unittest.TestCase):
    def setUp(self):
        self.hits = [dict(chunk_id=str(i), metadata=dict(title=f"City {i}", source_url="url"),
                          text=text) for i, text in enumerate(
            ["Orin crosses the city of Cala.", "Vela crosses the city of Tora.",
             "A list"], 1)]
        self.dense = SimpleNamespace(model=object(), params=dict(dimension=2, batch_size=64))
        self.client = Mock()
        self.model = LocalGenerator({"generation": dict(model="fake", temperature=0,
                                    context_window=4096, max_retries=1)}, client=self.client)
        p = patch("src.generation.multisource.encode_texts",
                  side_effect=lambda m, texts, *args: (np.ones((len(texts), 2)), []))
        self.encoder = p.start()
        self.addCleanup(p.stop)

    def setup_chat(self, replies):
        self.client.chat.side_effect = [SimpleNamespace(message=SimpleNamespace(
            content=json.dumps(d))) for d in replies]

    def invoke(self, replies):
        self.setup_chat(replies)
        return generate_b(self.model, self.dense, Q, self.hits)

    def test_pair(self):
        r = self.invoke(PAIR)
        self.assertEqual(r["answer"], "Orin crosses Cala. [1] Vela crosses Tora. [2]")
        self.assertTrue(citations_ok(r, self.hits))
        self.assertEqual(r["model_calls"], 3)

    def test_no_answer(self):
        r = self.invoke([{"ids": []}])
        self.assertEqual((r["status"], r["claims"]), ("insufficient", []))

    def test_duplicate_id(self):
        self.assertEqual(self.invoke([{"ids": [1, 1]}]*2)["status"], "rejected")

    def test_unknown_id(self):
        self.assertEqual(self.invoke([{"ids": [99]}]*2)["status"], "rejected")

    def test_bool_id(self):
        self.assertEqual(self.invoke([{"ids": [True]}]*2)["status"], "rejected")

    def test_coverage(self):
        partial = PAIR[:2] + [dict(PAIR[2], coverage="incomplete")]
        r = self.invoke(partial * 2)
        self.assertEqual((r["status"], r["model_calls"], r["claims"]), ("rejected", 6, []))

    def test_unsupported_retry(self):
        bad = PAIR[:2] + [dict(PAIR[2], claim_1="unsupported")]
        self.assertEqual(self.invoke(bad + PAIR)["attempts"], 2)

    def test_unrelated_removed(self):
        bad = PAIR[:2] + [dict(PAIR[2], claim_1="unrelated")]
        r = self.invoke(bad + [{"ids": [1]}])
        self.assertEqual(r["status"], "rejected")
        self.assertEqual(r["evidence_trace"][1]["available"], 1)

    def test_injected_label(self):
        r = self.invoke([PAIR[0], dict(PAIR[1], claim_1="Orin [99]")]*2)
        self.assertEqual(r["status"], "rejected")

    def test_rebinding(self):
        r = self.invoke(PAIR)
        r["claims"][1]["chunk_id"] = "1"
        self.assertFalse(citations_ok(r, self.hits))

    def test_altered_quote(self):
        r = self.invoke(PAIR)
        r["claims"][1]["quote"] = "Invented statement"
        self.assertFalse(citations_ok(r, self.hits))

    def test_heading_filtered(self):
        self.assertEqual(len(candidates(self.dense, Q, self.hits)), 2)

    def test_cli(self):
        self.setup_chat(PAIR)
        engine = Mock(dense=self.dense)
        engine.search.return_value = self.hits
        with patch.object(ask_b, "HybridSearch", return_value=engine), \
                patch.object(ask_b, "LocalGenerator", return_value=self.model), \
                redirect_stdout(StringIO()) as output:
            self.assertEqual(ask_b.main([Q, "--json"]), 0)
        row = json.loads(output.getvalue())
        self.assertTrue(row["valid_citation"])
        self.assertNotIn("evidence_trace", row)

    def test_protected_output(self):
        with TemporaryDirectory() as tmp:
            (Path(tmp) / "experiments" / "multisource-b").mkdir(parents=True)
            self.assertRaises(FileExistsError, ask_b.evaluate, None, None, Path(tmp))

    def test_recall_is_chunk_based(self):
        case = dict(type="complex", relevant_chunk_ids=["1", "4"], query_id="example",
                    expected_answer="hidden")
        result = dict(self.invoke(PAIR), sources=self.hits)
        self.assertEqual(ask_b.measure(case, result)["recall5"], 0.5)
        self.assertNotIn("hidden", str(self.client.chat.call_args_list))
