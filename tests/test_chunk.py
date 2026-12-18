import json
from pathlib import Path

import pytest

from src.ingestion.chunk import chunk_document, token_windows


@pytest.mark.parametrize("total,expected", [
    (0, []), (1, [(0, 1)]), (220, [(0, 220)]),
    (221, [(0, 220), (187, 221)]),
    (407, [(0, 220), (187, 407)]),
    (408, [(0, 220), (187, 407), (374, 408)]),
])
def test_windows(total, expected):
    assert list(token_windows(total, 220, 33)) == expected


@pytest.mark.parametrize("size,overlap", [(0, 0), (220, -1), (220, 220), (220, 221)])
def test_invalid_parameters(size, overlap):
    with pytest.raises(ValueError):
        list(token_windows(10, size, overlap))


class SmallTokenizer:
    is_fast = True

    def __call__(self, text, **kwargs):
        assert text == "Geralt\nCiri"
        assert not kwargs["add_special_tokens"]
        # Fixed offsets for ge, ##ral, ##t and ciri.
        return {"offset_mapping": [(0, 2), (2, 5), (5, 6), (7, 11)],
                "input_ids": [1, 2, 3, 4]}


def test_wordpiece_offsets():
    doc = {"doc_id": "witcher-1", "title": "Test", "text": "Geralt\nCiri"}
    chunks = list(chunk_document(doc, SmallTokenizer(), 3, 1))
    assert [c["text"] for c in chunks] == ["Geralt", "t\nCiri"]
    assert [c["chunk_id"] for c in chunks] == ["witcher-1-0000", "witcher-1-0001"]
    assert chunks[1]["title"] == "Test"
    assert doc["text"] == "Geralt\nCiri"


def test_cached_minilm():
    transformers = pytest.importorskip("transformers")
    root = Path(__file__).resolve().parents[1]
    config = json.loads((root / "config/settings.json").read_text(encoding="utf-8-sig"))
    try:
        tokenizer = transformers.AutoTokenizer.from_pretrained(
            config["embeddings"]["model"], local_files_only=True
        )
    except OSError:
        pytest.skip("MiniLM tokenizer is not cached")
    path = root / config["paths"]["documents"]
    with path.open(encoding="utf-8") as source:
        doc = next(json.loads(line) for line in source if '"Geralt of Rivia"' in line
                   and json.loads(line)["title"] == "Geralt of Rivia")
    params = config["chunking"]
    chunks = list(chunk_document(doc, tokenizer, **params))
    assert len(chunks) > 1
    assert chunks == list(chunk_document(doc, tokenizer, **params))
    assert len({c["chunk_id"] for c in chunks}) == len(chunks)
    assert chunks[0]["char_start"] == 0
    assert chunks[-1]["char_end"] == len(doc["text"])
    for i, c in enumerate(chunks):
        assert c["chunk_index"] == i
        assert c["text"] == doc["text"][c["char_start"]:c["char_end"]]
        assert 0 < c["token_count"] <= 220
        if i:
            assert chunks[i-1]["token_end"] - c["token_start"] == 33
    print(f"Geralt of Rivia: {len(chunks)} chunks, {chunks[-1]['token_end']} tokens")
