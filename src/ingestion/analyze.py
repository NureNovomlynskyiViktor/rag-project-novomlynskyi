"""Compute Data Card statistics for the selected source revisions and exports."""

import json
import re
from collections import Counter
from pathlib import Path
from statistics import mean, median

from .extract import extract_archive, iter_articles

ROOT = Path(__file__).resolve().parents[2]
WORD = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)*")


def records(path):
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            yield json.loads(line)


def main():
    settings = json.loads((ROOT / "config/settings.json").read_text(encoding="utf-8-sig"))
    paths = settings["paths"]
    documents = ROOT / paths["documents"]
    chunks = ROOT / paths["chunks"]
    revisions = {}
    categories = Counter()
    words = Counter()
    clean_chars = 0
    for doc in records(documents):
        key = (doc["page_id"], doc["revision_id"])
        if key in revisions:
            raise ValueError("Duplicate revision")
        revisions[key] = doc["doc_id"]
        categories[doc["category"]] += 1
        clean_chars += len(doc["text"])
        words.update(WORD.findall(doc["text"].casefold().replace("’", "'")))

    pending = set(revisions)
    candidates = raw_chars = 0
    for article in iter_articles(extract_archive(ROOT / paths["raw_data"])):
        candidates += 1
        key = (article.page_id, article.revision_id)
        if key in pending:
            raw_chars += len(article.text)
            pending.remove(key)
    if pending or not raw_chars:
        raise ValueError("Check source dump and revision IDs")

    lengths = []
    per_doc = Counter()
    ends = {}
    overlap = settings["chunking"]["chunk_overlap"]
    size = settings["chunking"]["chunk_size"]
    for chunk in records(chunks):
        key = chunk["doc_id"]
        n = chunk["token_count"]
        start = ends[key] - overlap if key in ends else 0
        if (chunk["chunk_index"] != per_doc[key] or chunk["token_start"] != start
                or chunk["token_end"] != start + n or not 0 < n <= size):
            raise ValueError(f"Invalid window: {chunk['chunk_id']}")
        ends[key] = chunk["token_end"]
        per_doc[key] += 1
        lengths.append(n)
    if set(ends) != set(revisions.values()):
        raise ValueError("Document and chunk exports differ")

    print("WITCHER CODEX - CORPUS STATISTICS")
    print("Main namespace, excluding redirects:", candidates)
    print("Selected documents:", len(revisions))
    print("Selected raw characters:", raw_chars)
    print("Clean characters:", clean_chars)
    print(f"Character reduction: {100 * (1 - clean_chars / raw_chars):.2f}%")
    print("Documents JSONL bytes:", documents.stat().st_size)
    print("Chunks JSONL bytes:", chunks.stat().st_size)
    print("Words:", words.total())
    print("Distinct words:", len(words))
    print("Original tokens:", sum(ends.values()))
    print("Tokens with overlap:", sum(lengths))
    print("Chunks:", len(lengths))
    print("Min / max tokens:", min(lengths), "/", max(lengths))
    print(f"Mean tokens: {mean(lengths):.2f}")
    print("Median tokens:", median(lengths))
    print(f"Mean chunks per document: {mean(per_doc.values()):.2f}")
    print("Single-chunk documents:", list(per_doc.values()).count(1))
    print("Full windows:", lengths.count(size))
    print("Chunks under 50 tokens:", sum(n < 50 for n in lengths))
    print("\nDOCUMENTS BY CATEGORY")
    for category, count in categories.most_common():
        print(f"{category:20} {count:6}")
    print("\nTOP 20 WORDS (including stop words)")
    for word, count in words.most_common(20):
        print(f"{word:20} {count:6}")


    filtered = Counter({w: n for w, n in words.items() if w not in STOP_WORDS})
    top = filtered.most_common(20)
    print("\nTOP 20 WORDS (excluding stop words)")
    for word, count in top:
        print(f"{word:20} {count:6}")
    plot_statistics(categories, lengths, size, top)


# Fixed English stop list for the supplementary chart only.
STOP_WORDS = frozenset("""
a about above after again against all also am an and any are as at back be because
been before being below between both but by can could did do does doing down during
each even few first for from further get go had has have having he her here hers
herself him himself his how however i if in into is it its itself just later like
me might more most must my myself no nor not of off on once one only or other our
ours out over own same she should so some such than that the their theirs them
themselves then there these they this those though through to too two under until
up us very was we were what when where which while who whom why will with would
you your yours yourself
""".split())

LABELS = {
    "character": "Персонажі", "location": "Локації", "quest": "Квести",
    "creature": "Істоти", "organization": "Організації", "concept": "Поняття",
    "region": "Регіони", "event": "Події", "artifact": "Артефакти",
}


def plot_statistics(categories, lengths, size, top):
    from matplotlib.figure import Figure
    from matplotlib.ticker import MaxNLocator

    directory = ROOT / "reports/lab-2/figures"
    directory.mkdir(parents=True, exist_ok=True)
    blue, teal, ink = "#245486", "#08796F", "#172E45"

    def canvas(height, title, subtitle, left):
        fig = Figure(figsize=(10, height), facecolor="white")
        fig.text(.035, 1-.42/height, title, fontsize=18, weight="bold", color=ink)
        fig.text(.035, 1-.77/height, subtitle, fontsize=12, color="#465D70")
        ax = fig.add_axes([left, .68/height, .965-left, 1-1.72/height])
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=7, labelsize=11, colors=ink)
        ax.set_axisbelow(True)
        return fig, ax

    def save(fig, name):
        fig.savefig(directory / name, dpi=300, facecolor="white")
        print("Saved:", (directory / name).relative_to(ROOT))

    def bars(rows, title, subtitle, name, color, margin):
        fig, ax = canvas(1.85 + len(rows)*.38, title, subtitle, margin)
        labels, values = zip(*rows)
        rects = ax.barh(labels, values, color=color, height=.63)
        ax.bar_label(rects, padding=5, color=ink, fontsize=11)
        ax.set_ylim(len(rows)-.5, -.5)
        ax.set_xlim(0, max(values)*1.14)
        ax.xaxis.set_major_locator(MaxNLocator(6, integer=True))
        ax.grid(axis="x", color="#DEE6EC")
        save(fig, name)

    bars([(LABELS.get(k, k), v) for k, v in categories.most_common()],
         "Розподіл документів за категоріями",
         f"Кількість документів у кожній категорії  ·  Усього {categories.total()}",
         "category_distribution.png", blue, .19)
    bars(top, "20 найчастотніших слів без стоп-слів",
         "Кількість вживань в очищених документах без урахування регістру",
         "top_words.png", teal, .17)

    # Separate the spike at the maximum so the short-chunk distribution is legible.
    short = [n for n in lengths if n < size]
    full = len(lengths) - len(short)
    fig, ax = canvas(5.3, "Розподіл розмірів чанків",
                     f"Повні ({size} токенів) — {full} ({full/len(lengths):.2%})"
                     f"     ·     На гістограмі лише коротші чанки — {len(short)}", .105)
    edges = list(range(0, size, 20)) + [size]
    counts, _, rects = ax.hist(short, bins=edges, color=blue, edgecolor="white")
    ax.bar_label(rects, labels=[str(int(n)) if n else "" for n in counts],
                 fontsize=11, padding=4, color=ink)
    ax.set_ylim(0, max(1, max(counts))*1.2)
    ax.set_xticks(edges)
    ax.set_xlim(0, size)
    ax.set_xlabel("Кількість токенів у чанку", fontsize=12, color=ink, labelpad=8)
    ax.set_ylabel("Кількість чанків", fontsize=12, color=ink, labelpad=8)
    ax.yaxis.set_major_locator(MaxNLocator(5, integer=True))
    ax.grid(axis="y", color="#DEE6EC")
    save(fig, "chunk_size_distribution.png")


if __name__ == "__main__":
    main()
