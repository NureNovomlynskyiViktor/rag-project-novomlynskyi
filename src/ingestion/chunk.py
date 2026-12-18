"""Sliding windows over the original document's token offsets."""

from collections.abc import Iterator


def token_windows(total: int, size: int, overlap: int) -> Iterator[tuple[int, int]]:
    if total < 0 or size <= 0 or not 0 <= overlap < size:
        raise ValueError("Require total >= 0 and 0 <= overlap < size")
    for start in range(0, total, size - overlap):
        end = min(start + size, total)
        yield start, end
        if end == total:
            break


def chunk_document(document: dict, tokenizer, chunk_size: int, chunk_overlap: int) -> Iterator[dict]:
    """Use zero-based indices and exclusive end positions. No special tokens."""
    if not tokenizer.is_fast:
        raise ValueError("A fast tokenizer is required for character offsets")
    text = document["text"]
    if not text.strip() or not document["doc_id"]:
        raise ValueError("Missing text or document ID")

    encoded = tokenizer(
        text, add_special_tokens=False, truncation=False,
        return_offsets_mapping=True, verbose=False,
    )
    offsets = encoded["offset_mapping"]
    if not offsets or len(offsets) != len(encoded["input_ids"]):
        raise ValueError(f"Invalid token offsets for {document['doc_id']}")

    windows = token_windows(len(offsets), chunk_size, chunk_overlap)
    for index, (start, end) in enumerate(windows):
        left = offsets[start][0] if start else 0
        right = offsets[end - 1][1] if end < len(offsets) else len(text)
        if not 0 <= left < right <= len(text):
            raise ValueError(f"Invalid character range for {document['doc_id']}")
        yield {
            **document,
            "chunk_id": f"{document['doc_id']}-{index:04d}",
            "chunk_index": index,
            "token_start": start,
            "token_end": end,
            "token_count": end - start,
            "char_start": left,
            "char_end": right,
            "text": text[left:right],
        }
