"""Regression tests for the Lab 5 dataset. No model or index required."""
from copy import deepcopy
import unittest

from scripts.check_gold_set import load_data, validate


class TestGoldSet(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.gold, cls.originals, cls.chunks = load_data()

    def setUp(self):
        self.rows = deepcopy(self.gold)

    def check(self):
        return validate(self.rows, self.originals, self.chunks)

    def test_dataset(self):
        counts, size = self.check()
        self.assertEqual(size, 6304)
        self.assertEqual(counts, {"standard": 25, "complex": 6, "negative": 5})

    def test_duplicate_id(self):
        self.rows[-1]["query_id"] = self.rows[0]["query_id"]
        self.assertRaises(ValueError, self.check)

    def test_duplicate_question(self):
        self.rows[-1]["query"] = "  " + self.rows[0]["query"].upper()
        self.assertRaises(ValueError, self.check)

    def test_changed_original(self):
        self.rows[0]["query"] += " Explain."
        self.assertRaises(ValueError, self.check)

    def test_unknown_chunk(self):
        self.rows[25]["relevant_chunk_ids"][0] = "missing"
        self.assertRaises(ValueError, self.check)

    def test_wrong_quote(self):
        self.rows[25]["evidence_quotes"].reverse()
        self.assertRaises(ValueError, self.check)

    def test_one_source(self):
        for key in ("relevant_chunk_ids", "evidence_quotes"):
            self.rows[25][key].pop()
        self.assertRaises(ValueError, self.check)

    def test_repeated_source(self):
        for key in ("relevant_chunk_ids", "evidence_quotes"):
            self.rows[25][key][1] = self.rows[25][key][0]
        self.assertRaises(ValueError, self.check)

    def test_negative_with_answer(self):
        self.rows[-1]["expected_answer"] = "A guess."
        self.assertRaises(ValueError, self.check)

    def test_negative_with_source(self):
        for key in ("relevant_chunk_ids", "evidence_quotes"):
            self.rows[-1][key] = self.rows[0][key]
        self.assertRaises(ValueError, self.check)

    def test_missing_answer(self):
        del self.rows[1]["expected_answer"]
        self.assertRaises(ValueError, self.check)

    def test_too_few_complex(self):
        del self.rows[25:27]
        self.assertRaises(ValueError, self.check)
