"""Offline metric and pipeline tests using simulated Ollama responses."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import Mock

from scripts.evaluate_rag import run, save
from src.evaluation.rag import score, summary
from src.generation.generator import LocalGenerator
from src.generation.prompt import REFUSAL


class TestRagEvaluation(unittest.TestCase):
    def setUp(self):
        self.hits = [dict(chunk_id=str(i), text=f"Fact {i}.",
                          metadata={"title": f"Title {i}"}) for i in range(1, 7)]
        self.case = dict(query_id="q001", query="Which fact?", type="standard",
                         relevant_chunk_ids=["2"], expected_answer="Hidden label")
        self.good = dict(status="accepted", source=2, answer="Fact 2. [2]",
                         chunk_id="2", quote="Fact 2.", attempts=1, errors=[])
        self.no = dict(status="insufficient", source=None, answer=REFUSAL,
                       chunk_id=None, quote=None, attempts=1, errors=[])
        self.neg = dict(self.case, type="negative", relevant_chunk_ids=[],
                        expected_answer=REFUSAL, query_id="q032")

    def test_standard(self):
        row = score(self.case, self.hits, self.good)
        self.assertEqual(row["recall5"], 1)
        self.assertTrue(row["valid_citation"])
        self.assertIsNone(row["correct_refusal"])

    def test_complex_boundary(self):
        case = dict(self.case, type="complex", relevant_chunk_ids=["5", "6"])
        self.assertEqual(score(case, self.hits, self.no)["recall5"], 0.5)

    def test_citation_errors(self):
        for field, value in [("source", True), ("source", 0), ("source", 6),
                             ("answer", "Text [1] [2]"), ("answer", "Fact 2."),
                             ("quote", "Fact 3."), ("chunk_id", "1")]:
            with self.subTest(field=field, value=value):
                result = dict(self.good, **{field: value})
                self.assertFalse(score(self.case, self.hits, result)["valid_citation"])

    def test_negative(self):
        row = score(self.neg, self.hits, self.no)
        self.assertIsNone(row["recall5"])
        self.assertIsNone(row["valid_citation"])
        self.assertTrue(row["correct_refusal"])

    def test_validator_fallback(self):
        row = score(self.neg, self.hits, dict(self.no, status="rejected", attempts=2))
        self.assertTrue(row["correct_refusal"])
        lines = summary([dict(row, elapsed_s=0)])
        self.assertIn("1/1", next(x for x in lines if "Validator" in x))
        self.assertIn("0/1", next(x for x in lines if "Explicit" in x))

    def test_unsafe_refusal(self):
        for result in (self.good, dict(self.no, quote="Fact 2."), dict(self.no, answer="Guess")):
            self.assertFalse(score(self.neg, self.hits, result)["correct_refusal"])

    def test_empty_denominator(self):
        lines = summary([dict(score(self.neg, self.hits, self.no), elapsed_s=0)])
        self.assertIn("N/A", lines[0])
        self.assertIn("N/A", next(x for x in lines if "Valid citations" in x))

    def test_macro(self):
        cases = [self.case, dict(self.case, type="complex", relevant_chunk_ids=["1", "6"]),
                 self.neg]
        rows = [dict(score(c, self.hits, self.no), elapsed_s=1) for c in cases]
        self.assertIn("75.00%", summary(rows)[0])

    def test_pipeline_and_files(self):
        engine, client = Mock(), Mock()
        engine.search.return_value = self.hits[:5]
        model = LocalGenerator({"generation": dict(model="test", temperature=0,
                                                   context_window=4096)}, client=client)
        responses = [dict(evidence_id=2, answer="Fact 2."), dict(verdict="supported"),
                     dict(evidence_id=0, answer="")]
        client.chat.side_effect = [SimpleNamespace(message=SimpleNamespace(content=json.dumps(d)))
                                   for d in responses]
        with TemporaryDirectory() as tmp, redirect_stdout(StringIO()):
            rows = run([self.case, self.neg], engine, model)
            self.assertTrue(rows[0]["valid_citation"])
            self.assertTrue(rows[1]["correct_refusal"])
            self.assertNotIn("Hidden label", str(client.chat.call_args_list))
            save(rows, Path(tmp), "Test")
            path = Path(tmp) / "evaluation-results.jsonl"
            self.assertEqual(list(map(json.loads, path.read_text().splitlines())), rows)
            self.assertIn("q032", path.with_suffix(".md").read_text(encoding="utf-8"))
