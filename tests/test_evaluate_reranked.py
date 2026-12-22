"""Offline regression checks for the paired evaluation CLI."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from scripts import evaluate_reranked as ev


class TestEvaluateReranked(unittest.TestCase):
    def setUp(self):
        self.case = dict(query_id="q001", type="standard", query="Question?",
                         expected_answer="Hidden", relevant_chunk_ids=["x"])
        self.old = dict(self.case, status="accepted", answer="Hidden [1]", recall5=1,
                        valid_citation=True, correct_refusal=None, retrieved_ids=["x"],
                        attempts=1, elapsed_s=1)

    def test_duplicates(self):
        self.assertRaises(ValueError, ev.align, [self.case], [self.old, self.old])

    def test_changed_gold(self):
        self.assertRaises(ValueError, ev.align, [dict(self.case, expected_answer="Other")],
                          [self.old])

    def test_order(self):
        extra = dict(self.old, query_id="q002")
        self.assertEqual(ev.align([self.case, extra], [extra, self.old]), [self.old, extra])

    def test_lost_acceptance(self):
        new = dict(self.old, status="rejected", valid_citation=None)
        self.assertIn("No longer accepted: q001", ev.changes([self.old], [new]))

    def test_refusal(self):
        self.assertIn("Negative refusal failures: q001",
                      ev.changes([self.old], [dict(self.old, correct_refusal=False)]))

    def test_main(self):
        with TemporaryDirectory() as tmp, patch.object(ev, "ROOT", Path(tmp)), \
                patch.object(ev, "load_data", return_value=([self.case], [], [{}])), \
                patch.object(ev, "validate"), patch.object(ev, "HybridSearch") as hybrid, \
                patch.object(ev, "LocalGenerator") as model, \
                patch.object(ev, "generate_reranked") as generate, redirect_stdout(StringIO()):
            (ev.ROOT / "config").mkdir()
            (ev.ROOT / "config/settings.json").write_text("{}")
            folder = ev.ROOT / "reports/lab-5"
            (folder / "evaluation").mkdir(parents=True)
            baseline = folder / "evaluation" / "evaluation-results.jsonl"
            baseline.write_text(json.dumps(self.old))
            engine = hybrid.return_value
            engine.size, engine.top_k = 1, 5
            engine.search.return_value = [{"chunk_id": "x", "text": "Fact."}]
            model.return_value.params = {"model": "fake"}
            generate.return_value = dict(status="accepted", source=1, chunk_id="x",
                                         quote="Fact.", answer="Fact [1]", attempts=1)
            ev.main()
            generate.assert_called_once_with(model.return_value, engine.dense, "Question?",
                                             engine.search.return_value)
            self.assertEqual(baseline.read_text(), json.dumps(self.old))
            self.assertEqual(len(list((folder / "experiments" / "reranked-a").iterdir())), 3)
            self.assertRaises(FileExistsError, ev.main)
