import unicodedata
from collections.abc import Mapping

from .select import Candidate, calculate_priority


def content_key(text: str) -> str:
    normalized = unicodedata.normalize("NFC", text.casefold())
    return " ".join(normalized.split())


def deduplicate_candidates(
    candidates: list[Candidate],
    texts: Mapping[int, str],
    config: dict,
) -> tuple[list[Candidate], list[tuple[Candidate, Candidate]]]:
    """Return unique candidates and (discarded, retained) pairs."""
    if len({item.page_id for item in candidates}) != len(candidates):
        raise ValueError("Duplicate page IDs")

    def rank(item: Candidate) -> tuple[int, int]:
        return -calculate_priority(item, config), item.page_id

    retained: dict[str, Candidate] = {}
    duplicates = []
    for item in sorted(candidates, key=rank):
        key = content_key(texts[item.page_id])
        if not key:
            raise ValueError(f"Empty document: {item.title}")
        if key in retained:
            duplicates.append((item, retained[key]))
        else:
            retained[key] = item

    return list(retained.values()), duplicates