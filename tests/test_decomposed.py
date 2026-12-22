"""Offline checks of the C prototype with simulated encoder and model."""
from contextlib import redirect_stdout
from io import StringIO
import json
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

import numpy as np

from scripts import ask_c as cli
from src.generation.decomposed import ask_c, bind, shortlist, split_question
from src.generation.generator import LocalGenerator

Q = "Which river crosses Cala, and which river crosses Tora?"


class TestDecomposed(unittest.TestCase):
    def setUp(self):
        self.client = Mock()
        self.model = LocalGenerator(dict(generation=dict(model="mock", temperature=0,
                                    context_window=4096, max_retries=1)), client=self.client)
        self.engine = Mock()
        self.engine.dense.params = dict(dimension=2, batch_size=8)
        self.hits = [dict(chunk_id=str(i), metadata=dict(title="Town", source_url="url"),
                          text=t) for i, t in enumerate(
            ["Orin crosses the town of Cala.", "Vela crosses the town of Tora.",
             "The trail is nicknamed \"The Fox\"."], 1)]
        self.engine.search.side_effect = [self.hits, [self.hits[1], self.hits[0], self.hits[2]]]
        self.ok = dict(verdict="supported")
        self.seq = [dict(id=1, span="Orin"), self.ok, dict(id=1, span="Vela"), self.ok]
        p = patch("src.generation.decomposed.encode_texts",
                  side_effect=lambda m, texts, *args: (np.ones((len(texts), 2)), []))
        p.start()
        self.addCleanup(p.stop)

    def reply(self, seq):
        self.client.chat.side_effect = [SimpleNamespace(message=SimpleNamespace(
            content=json.dumps(d))) for d in seq]

    def test_split(self):
        self.assertEqual(split_question(Q), ["Which river crosses Cala?", "Which river crosses Tora?"])

    def test_preserve_compound_subject(self):
        q = "Where did Ada and Jo meet?"
        self.assertEqual(split_question(q), [q])

    def test_compare(self):
        parts = split_question("Compare the habitats of bats and owls.")
        self.assertEqual(parts, ["What are the habitats of bats?", "What are the habitats of owls?"])

    def test_citation_renumbering(self):
        self.reply(self.seq)
        r = ask_c(self.engine, self.model, Q)
        self.assertEqual(r["answer"], "Orin [1] Vela [2]")
        self.assertEqual(len(r["sources"]), 3)

    def test_distinct_lists(self):
        other = dict(self.hits[1], chunk_id="4")
        self.engine.search.side_effect = [self.hits, [other, self.hits[0], self.hits[2]]]
        self.reply(self.seq)
        r = ask_c(self.engine, self.model, Q)
        self.assertEqual(r["answer"], "Orin [1] Vela [4]")
        self.assertEqual(r["sources"][3]["chunk_id"], "4")

    def test_partial_refusal(self):
        self.reply(self.seq[:2]+[dict(id=0, span="")])
        r = ask_c(self.engine, self.model, Q)
        self.assertEqual((r["answer"], r["claims"]), ("Insufficient information.", []))

    def test_no_invented_span(self):
        self.assertRaises(ValueError, bind, Q, self.hits, {1: (1,self.hits[0]["text"])},
                          dict(id=1, span="Vela"))

    def test_id_type(self):
        self.assertRaises(ValueError, bind, Q, self.hits, {1: (1,self.hits[0]["text"])},
                          dict(id=True, span="Orin"))

    def test_nickname_cue(self):
        result = shortlist(self.engine.dense, "What is its nickname?", self.hits)
        self.assertEqual(result[1][0], 3)

    def test_nickname_relation(self):
        self.assertRaises(ValueError, bind, "What is its nickname?", self.hits,
                          {1: (3, self.hits[2]["text"])}, dict(id=1, span="trail"))

    def test_retry(self):
        self.reply([dict(id=1, span="bad"), *self.seq])
        r = ask_c(self.engine, self.model, Q)
        self.assertEqual(r["status"], "accepted")
        self.assertEqual(len(r["parts"][0]["trace"]), 2)

    def test_main(self):
        self.reply(self.seq)
        with patch.object(cli, "HybridSearch", return_value=self.engine), \
                patch.object(cli, "LocalGenerator", return_value=self.model), \
                redirect_stdout(StringIO()) as out:
            self.assertEqual(cli.main([Q, "--json"]), 0)
        data = json.loads(out.getvalue())
        self.assertEqual(data["answer"], "Orin [1] Vela [2]")
        self.assertNotIn("trace", data["parts"][0])
