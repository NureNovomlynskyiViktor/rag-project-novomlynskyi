import json
from unittest import TestCase
from unittest.mock import Mock

from src.generation.generator import LocalGenerator
from src.generation.prompt import REFUSAL, build_messages


class TestGeneration(TestCase):
    def setUp(self):
        self.hits = [dict(chunk_id=str(i), text=f"Text {i}", metadata={"title": "Mörhogg"})
                     for i in [17, 4, 12, 9, 18]]
        self.client = Mock()
        self.model = LocalGenerator({"generation": dict(
            model="qwen2.5:3b", temperature=0.0, context_window=4096)}, client=self.client)

    def test_order(self):
        system, user = build_messages("Question?", self.hits)
        self.assertIn(REFUSAL, system["content"])
        data = json.loads(user["content"])
        self.assertEqual([s["number"] for s in data["sources"]], [1, 2, 3, 4, 5])
        self.assertEqual([s["text"] for s in data["sources"]], [h["text"] for h in self.hits])
        self.assertEqual(data["sources"][0]["title"], "Mörhogg")

    def test_count(self):
        for hits in [[], self.hits[:2], self.hits * 2]:
            with self.assertRaises(ValueError):
                build_messages("Question?", hits)

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            build_messages("Question?", [self.hits[0]] * 3)

    def test_empty_inputs(self):
        with self.assertRaises(ValueError):
            self.model.generate(" ", self.hits)
        self.hits[1]["text"] = " "
        with self.assertRaises(ValueError):
            self.model.generate("Question?", self.hits)
        self.client.chat.assert_not_called()

    def test_options(self):
        self.client.chat.return_value.message.content = " Answer [2]. "
        self.assertEqual(self.model.generate("Test", self.hits[:3]), "Answer [2].")
        args = self.client.chat.call_args.kwargs
        self.assertEqual(args["model"], "qwen2.5:3b")
        self.assertEqual(args["options"]["num_ctx"], 4096)
        self.assertEqual(args["options"]["temperature"], 0.0)
        self.assertFalse(args["stream"])

    def test_connection_error(self):
        self.client.chat.side_effect = ConnectionError("unavailable")
        with self.assertRaises(ConnectionError):
            self.model.generate("Test", self.hits)
