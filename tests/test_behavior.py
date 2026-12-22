"""Offline checks for the behavioral test runner, independent of model quality."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from scripts.check_behavior import CASES, assess, run, save


class TestBehavior(unittest.TestCase):
    def setUp(self):
        self.hits = [dict(chunk_id="x", text="Example quote.")]
        self.result = dict(status="accepted", answer="The Witchers Trail [1]",
                           source=1, chunk_id="x", quote="Example quote.", attempts=1)

    def test_nickname(self):
        self.assertEqual(assess(self.result, self.hits, ("The Killer",)),
                         "expected fact missing")

    def test_accents(self):
        self.result["answer"] = "Wraiths of Morhogg [1]"
        self.assertEqual(assess(self.result, self.hits, ("Wraiths of Mörhogg",)), "pass")

    def test_competing_fact(self):
        self.result["answer"] = "Vizima or Tretogor [1]"
        self.assertEqual(assess(self.result, self.hits, ("Vizima",), ("Tretogor",)),
                         "competing fact present")

    def test_citation(self):
        self.result["chunk_id"] = "wrong"
        self.assertEqual(assess(self.result, self.hits, ("Trail",)), "invalid citation")

    def test_word_boundaries(self):
        self.result["answer"] = "Thaneddisland [1]"
        self.assertEqual(assess(self.result, self.hits, ("Thanedd",)), "expected fact missing")

    def test_paired_failure_and_report(self):
        engine = Mock()
        engine.search.return_value = self.hits
        answers = [dict(self.result, answer=f"{aliases[0]} [1]")
                   for steps in CASES.values() for _, aliases in steps]
        answers[3].update(status="insufficient", answer="Insufficient information.",
                          source=None, chunk_id=None, quote=None)
        with patch("scripts.check_behavior.generate_checked", side_effect=answers), \
                redirect_stdout(StringIO()), TemporaryDirectory() as tmp:
            rows = run(engine, Mock())
            self.assertEqual(engine.search.call_count, 10)
            self.assertEqual([r["name"] for r in rows if not r["passed"]], ["INV1"])
            path = Path(tmp) / "report.md"
            save(rows, path, "Fixture")
            self.assertIn("Passed: 5/6", path.read_text(encoding="utf-8"))
