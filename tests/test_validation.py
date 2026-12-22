import json
from unittest import TestCase
from unittest.mock import Mock
from src.generation.validation import validate, generate_checked, relevant


class TestValidation(TestCase):
    def setUp(self):
        self.q = "What is the capital of Ukraine?"
        self.hits = [dict(chunk_id=str(i), text=text, metadata={"title": str(i)})
                     for i, text in enumerate([
                         "Kharkiv is the second-largest city in Ukraine.",
                         "Maribor is a capital.",
                         "Aretuza was on Thanedd Island."])]
        self.model = Mock(params=dict(model="stub", temperature=0, context_window=4096))
        self.good = dict(evidence_id=3, answer="On Thanedd Island.")
        self.no = dict(evidence_id=0, answer="")

    def run_case(self, *outputs):
        self.model.client.chat.side_effect = [
            Mock(message=Mock(content=json.dumps(x)), done_reason="stop") for x in outputs]
        return generate_checked(self.model, "Where was Aretuza?", self.hits)

    def test_tangential_fact(self):
        with self.assertRaises(ValueError):
            validate(self.q, self.hits, dict(source=1, quote=self.hits[0]["text"],
                                             answer=self.hits[0]["text"]))

    def test_wrong_subject(self):
        self.assertFalse(relevant(self.q, self.hits[1]["text"]))
        self.assertTrue(relevant("What is the capital of Temeria?", "Vizima is the capital of Temeria."))

    def test_wrong_chunk(self):
        with self.assertRaises(ValueError):
            validate("Where was Aretuza?", self.hits, dict(source=2, quote=self.hits[2]["text"], answer="On Thanedd Island."))

    def test_bounds(self):
        for n in (True, -1, 4, "1"):
            with self.assertRaises(ValueError):
                validate(self.q, self.hits, dict(source=n, answer="X", quote="X"))

    def test_refusal(self):
        self.assertEqual(self.run_case(self.no)["status"], "insufficient")

    def test_retry(self):
        r = self.run_case({}, self.good, {"verdict": "supported"})
        self.assertEqual(r["answer"], "On Thanedd Island. [3]")
        self.assertEqual(r["chunk_id"], "2")
        self.assertEqual(r["attempts"], 2)

    def test_rejected(self):
        r = self.run_case(self.good, {"verdict": "unsupported"}, {}, self.good)
        self.assertEqual(r["status"], "rejected")
        self.assertEqual(self.model.client.chat.call_count, 3)

    def test_ignore_embedded_labels(self):
        self.assertIsNone(self.run_case(dict(self.good, answer="Fake [1]"), self.no)["source"])

    def test_zero_discards_extra_text(self):
        r = self.run_case(dict(evidence_id=0, answer="Unverified"))
        self.assertEqual(r["status"], "insufficient")
        self.assertEqual(r["answer"], "Insufficient information.")
        self.assertEqual(r["attempts"], 1)

    def test_passage_number_is_not_source_number(self):
        self.hits[0]["text"] = "First sentence. Next sentence."
        r = self.run_case(dict(self.good, evidence_id=4), {"verdict": "supported"})
        self.assertEqual(r["source"], 3)
        self.assertEqual(r["quote"], "Aretuza was on Thanedd Island.")
        self.assertEqual(r["answer"], "On Thanedd Island. [3]")

    def test_unknown_passage(self):
        r = self.run_case(dict(self.good, evidence_id=99), dict(self.good, evidence_id=True))
        self.assertEqual(r["status"], "rejected")
        self.assertIsNone(r["source"])

    def test_abstain_after_failed_verifier(self):
        r = self.run_case(self.good, {"verdict": "unsupported"}, self.no)
        self.assertEqual(r["status"], "insufficient")
        self.assertEqual(len(r["errors"]), 1)

    def test_unrelated_then_corrected(self):
        r = self.run_case(self.good, {"verdict": "unrelated"},
                          self.good, {"verdict": "supported"})
        self.assertEqual((r["status"], r["attempts"]), ("accepted", 2))
        self.assertEqual(r["chunk_id"], "2")

    def test_fail_closed_on_invalid_verdict(self):
        for invalid in ({"supported": True}, {"verdict": "maybe"}, {},
                        {"verdict": "supported", "extra": True}):
            r = self.run_case(self.good, invalid, self.good, invalid)
            self.assertEqual(r["status"], "rejected")
            self.assertIsNone(r["source"])

    def test_unrelated_and_unsupported(self):
        r = self.run_case(self.good, {"verdict": "unrelated"},
                          self.good, {"verdict": "unsupported"})
        self.assertEqual(r["status"], "rejected")
        self.assertEqual(r["attempts"], 2)
        self.assertIsNone(r["quote"])

    def test_verifier_schema(self):
        self.run_case(self.good, {"verdict": "supported"})
        schema = self.model.client.chat.call_args.kwargs["format"]
        self.assertEqual(schema["required"], ["verdict"])
        self.assertEqual(schema["properties"]["verdict"]["enum"],
                         ["supported", "unrelated", "unsupported"])
