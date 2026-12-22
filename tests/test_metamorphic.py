"""Offline checks for paired retrieval and citation metrics."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from scripts.check_gold_set import load_data
from scripts.check_metamorphic import compare, pairs, save, summary


def sample(hit=1, chunk="x", source=1):
    return dict(query_id="q001", query="What?", relevant_chunk_ids=["x"],
                recall5=hit, status="accepted" if chunk else "insufficient",
                valid_citation=bool(chunk), chunk_id=chunk, source=source, answer="Example")


class TestMetamorphic(unittest.TestCase):
    def test_design(self):
        cases = list(pairs(load_data()[0]))
        self.assertEqual(len(cases), 10)
        self.assertEqual(len({a["query_id"] for _, a, b in cases}), 10)
        self.assertEqual(len({r["query"] for _, a, b in cases for r in (a, b)}), 20)
        self.assertEqual([g for g, _, _ in cases], ["MT1"] * 5 + ["MT2"] * 5)

    def test_position_independence(self):
        self.assertEqual(compare("MT1", sample(), sample(source=5))["jaccard"], 1)

    def test_equal_labels_different_chunks(self):
        self.assertEqual(compare("MT1", sample(), sample(chunk="y"))["jaccard"], 0)

    def test_one_sided(self):
        row = compare("MT1", sample(), sample(chunk=None))
        self.assertEqual(row["jaccard"], 0)
        self.assertFalse(row["both_cited"])

    def test_neither(self):
        row = compare("MT1", sample(0, None), sample(0, None))
        self.assertIsNone(row["jaccard"])
        self.assertEqual(row["change"], "both miss")
        self.assertIn("N/A", summary([row])[-2])

    def test_gain_loss_not_stable(self):
        rows = [compare("MT1", sample(i), sample(1-i)) for i in (0, 1)]
        self.assertEqual([r["change"] for r in rows], ["gain", "loss"])
        self.assertEqual(summary(rows)[1].split()[1:4], ["50.0%", "50.0%", "0.0%"])

    def test_wrong_reference(self):
        with self.assertRaises(ValueError):
            compare("MT1", sample(), dict(sample(), relevant_chunk_ids=["other"]))

    def test_reports(self):
        rows = [compare("MT2", sample(), sample())]
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            save(rows, folder, "baseline", "example")
            path = folder / "metamorphic-baseline.md"
            self.assertIn("both hit", path.read_text(encoding="utf-8"))
            self.assertEqual(json.loads(path.with_suffix(".jsonl").read_text()), rows[0])
