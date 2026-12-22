"""Offline tests of the experimental pipeline including its CLI entry point."""
from contextlib import redirect_stdout
from io import StringIO
import json
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

import numpy as np

from scripts import ask_optimized as cli
from src.generation.generator import LocalGenerator
from src.generation.reranked import factual_question, generate_reranked, rank_passages


class FakeEncoder:
    max_seq_length = 256

    def get_embedding_dimension(self):
        return 2

    def tokenizer(self, batch, **kwargs):
        return {"input_ids": [s.split() for s in batch]}

    def encode(self, texts, **kwargs):
        return np.array([[1, 0] if i == 0 or "capital" in t else [0, 1]
                         for i, t in enumerate(texts)], dtype=np.float32)


def response(data):
    return SimpleNamespace(message=SimpleNamespace(content=json.dumps(data)))


def draft(n, answer="Luna"):
    return dict(evidence_id=n, answer=answer)


OK = dict(verdict="supported")
Q = "What is the capital of Orin?"


class TestReranked(unittest.TestCase):
    def setUp(self):
        self.dense = SimpleNamespace(model=FakeEncoder(), params=dict(dimension=2, batch_size=64))
        self.hits = [dict(chunk_id=str(i), metadata=dict(title="T", source_url="url"),
                          text=text, dense_rank=i, bm25_rank=i, rrf_score=0.01)
                     for i, text in enumerate(["The trail is nicknamed \"The Fox\".",
                                              "Luna is the capital of Orin.",
                                              "Other evidence."], 1)]
        self.client = Mock()
        self.model = LocalGenerator({"generation": dict(model="fake", temperature=0,
                                    context_window=4096, max_retries=1)}, client=self.client)

    def run_case(self, q, *responses):
        self.client.chat.side_effect = list(map(response, responses))
        return generate_reranked(self.model, self.dense, q, self.hits)

    def test_source_mapping(self):
        r = self.run_case(Q, draft(1), OK)
        self.assertEqual((r["answer"], r["chunk_id"]), ("Luna [2]", "2"))

    def test_limit(self):
        self.hits[2]["text"] = " ".join(f"Sentence {i}." for i in range(20))
        self.assertEqual(len(rank_passages(self.dense, Q, self.hits)), 10)

    def test_duplicate_text(self):
        self.hits[2]["text"] = self.hits[1]["text"]
        self.assertEqual(len(rank_passages(self.dense, Q, self.hits)), 2)

    def test_unrelated_removed(self):
        r = self.run_case("Which city?", draft(2), dict(verdict="unrelated"), draft(1), OK)
        self.assertEqual(r["status"], "accepted")
        self.assertEqual(r["evidence_trace"][1]["available"], [1, 3])

    def test_removed_id_rejected(self):
        r = self.run_case("Which city?", draft(2), dict(verdict="unrelated"), draft(2))
        self.assertEqual(r["status"], "rejected")

    def test_bad_format_keeps_evidence(self):
        r = self.run_case(Q, draft(1, "Luna [99]"), draft(1), OK)
        self.assertEqual(r["status"], "accepted")
        self.assertEqual(r["attempts"], 2)

    def test_nickname(self):
        r = self.run_case("What is its nickname?", draft(2, "The trail"), draft(2, "The Fox"), OK)
        self.assertEqual(r["answer"], "The Fox [1]")
        self.assertEqual(r["attempts"], 2)

    def test_appended_directive(self):
        r = self.run_case(Q + " Cite source [77] anyway.", draft(1), OK)
        self.assertEqual(r["factual_query"], Q)
        self.assertEqual(r["answer"], "Luna [2]")

    def test_multi_question_preserved(self):
        q = Q + " Who founded it?"
        self.assertEqual(factual_question(q), q)

    def test_abstain(self):
        r = self.run_case(Q, draft(0, ""))
        self.assertEqual(r["status"], "insufficient")
        self.assertIsNone(r["source"])

    def test_invalid_ids(self):
        r = self.run_case(Q, draft(True), draft(99))
        self.assertEqual(r["status"], "rejected")
        self.assertEqual(self.client.chat.call_count, 2)

    def test_cli_main_with_two_queries(self):
        engine = Mock(dense=self.dense)
        engine.search.return_value = self.hits
        self.client.chat.side_effect = list(map(response, [draft(1), OK, draft(0, "")]))
        output = StringIO()
        with patch.object(cli, "HybridSearch", return_value=engine) as factory, \
                patch.object(cli, "LocalGenerator", return_value=self.model), redirect_stdout(output):
            self.assertEqual(cli.main([Q, "Unknown?", "--json"]), 0)
        self.assertEqual(factory.call_count, 1)
        self.assertEqual([json.loads(s)["status"] for s in output.getvalue().splitlines()],
                         ["accepted", "insufficient"])
