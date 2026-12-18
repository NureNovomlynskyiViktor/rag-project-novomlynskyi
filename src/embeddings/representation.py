"""Keep the original text index and the title-aware variant independent."""
from copy import deepcopy
from pathlib import Path


def cache_path(root, with_title):
    return root / "data/index" / ("embeddings_title.npz" if with_title else "embeddings.npz")


def settings_for(settings, with_title):
    cfg = deepcopy(settings)
    if with_title:
        path = Path(cfg["paths"]["vector_index"])
        cfg["paths"]["vector_index"] = path.with_name(path.name + "_title").as_posix()
        cfg["vector_store"]["collection"] += "_title"
    return cfg


def document_input(row, with_title):
    if not with_title:
        return row["text"]
    if not isinstance(row.get("title"), str) or not row["title"].strip():
        raise ValueError("Missing title for " + row["chunk_id"])
    return row["title"] + "\n" + row["text"]
