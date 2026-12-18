import json
from pathlib import Path

import pytest

from src.ingestion.pipeline import build_chunks, export_corpus


def tokenizer(text, **kwargs):
    return {"input_ids": list(range(len(text))),
            "offset_mapping": [(i, i+1) for i in range(len(text))]}


tokenizer.is_fast = True
PARAMS = {"chunk_size": 4, "chunk_overlap": 1}


def test_round_trip(tmp_path):
    docs = [{"doc_id": "a", "title": "Відьмак", "text": "ABC\nDEF"},
            {"doc_id": "b", "title": "Ciri", "text": "é"}]
    chunks = build_chunks(docs, tokenizer, PARAMS)
    assert [c["text"] for c in chunks] == ["ABC\n", "\nDEF", "é"]
    assert [c["chunk_index"] for c in chunks] == [0, 1, 0]
    a, b = tmp_path / "docs", tmp_path / "chunks"
    export_corpus(docs, chunks, a, b)
    for path, expected in [(a, docs), (b, chunks)]:
        with path.open(encoding="utf-8") as stream:
            assert [json.loads(line) for line in stream] == expected
        assert b"\r" not in path.read_bytes()


def test_duplicate_document():
    doc = {"doc_id": "a", "text": "abc"}
    with pytest.raises(ValueError):
        build_chunks([doc, doc], tokenizer, PARAMS)


def test_same_destination(tmp_path):
    with pytest.raises(ValueError):
        export_corpus([], [], tmp_path / "x", tmp_path / "x")


@pytest.mark.parametrize("failure", ["write", "rename"])
def test_keep_previous_export(tmp_path, monkeypatch, failure):
    a, b = tmp_path / "docs", tmp_path / "chunks"
    for path in (a, b):
        path.write_bytes(b"old")
    replace = Path.replace

    def simulate_error(self, target):
        if target == b:
            raise PermissionError("locked")
        return replace(self, target)

    monkeypatch.setattr(Path, "replace", simulate_error)
    chunks = [object()] if failure == "write" else [{"text": "new"}]
    with pytest.raises(TypeError if failure == "write" else PermissionError):
        export_corpus([{"text": "new"}], chunks, a, b)
    assert a.read_bytes() == b.read_bytes() == b"old"
