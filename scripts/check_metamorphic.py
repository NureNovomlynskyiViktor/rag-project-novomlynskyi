"""Paired recall and citation checks for the Witcher Codex pipeline."""
import argparse
from collections import Counter
import json
from statistics import mean

from scripts.check_gold_set import ROOT, load_data, validate
from scripts.evaluate_rag import run
from src.generation.generator import LocalGenerator

# Each paraphrase keeps the original query's single gold reference.
PAIRS = {
    "MT1": {
        "q006": "What is the nickname of the path leading to Kaer Morhen?",
        "q009": "Who established the magical academy on Thanedd Island in 839?",
        "q017": "What traveling caravan serves as the main base for the School of the Cat?",
        "q021": "Which two economic activities account for Redania's prosperity?",
        "q022": "Who elects the monarch of the Skellige Isles?",
    },
    "MT2": {
        "q002": "When he was with Pavetta, what alias was Ciri's father, Emhyr var Emreis, using?",
        "q003": "What name was given to Yennefer of Vengerberg at birth?",
        "q008": "Oxenfurt stands on which bank of the Pontar?",
        "q010": "Even if Geralt skips Tamara's room in Family Matters, which room must he investigate to advance the quest?",
        "q013": "In White Orchard, which herbalist gives Geralt the quest On Death's Bed?",
    },
}


def pairs(rows):
    index = {r["query_id"]: r for r in rows}
    for group, variants in PAIRS.items():
        for key, query in variants.items():
            base = index[key]
            if (base["type"] != "standard" or len(base["relevant_chunk_ids"]) != 1
                    or base["query"] == query):
                raise ValueError(f"Invalid pair {key}")
            yield group, base, dict(base, query=query)


def cited(row):
    if row["status"] == "accepted" and row["valid_citation"]:
        return {row["chunk_id"]}
    return set()


def compare(group, a, b):
    if a["query_id"] != b["query_id"] or a["relevant_chunk_ids"] != b["relevant_chunk_ids"]:
        raise ValueError("Mismatched references")
    left, right = cited(a), cited(b)
    union = left | right
    change = {(1, 1): "both hit", (0, 0): "both miss",
              (0, 1): "gain", (1, 0): "loss"}[a["recall5"], b["recall5"]]
    return dict(group=group, original=a, variant=b, change=change,
                both_cited=bool(left and right),
                jaccard=len(left & right) / len(union) if union else None)


def ratio(values):
    return f"{mean(values):.1%} (n={len(values)})" if values else "N/A (n=0)"


def summary(results):
    lines = ["Test           R@5 A   R@5 B   Stable  Hit/Hit  Miss/Miss  Gain  Loss"]
    for label in ("MT1", "MT2", "All"):
        rows = [r for r in results if label == "All" or r["group"] == label]
        if not rows:
            continue
        a = mean(r["original"]["recall5"] for r in rows)
        b = mean(r["variant"]["recall5"] for r in rows)
        c = Counter(r["change"] for r in rows)
        stable = (c["both hit"] + c["both miss"]) / len(rows)
        lines.append(f"{label:<13}{a:7.1%} {b:7.1%} {stable:8.1%}"
                     f"{c['both hit']:8} {c['both miss']:10} {c['gain']:5} {c['loss']:5}")
    usable = [r["jaccard"] for r in results if r["jaccard"] is not None]
    both = [r["jaccard"] for r in results if r["both_cited"]]
    lines += [f"MT3 mean Jaccard (at least one citation): {ratio(usable)}",
              f"MT3 mean Jaccard (both cited): {ratio(both)}",
              f"Same chunk: {sum(v == 1 for v in both)} | Different: {sum(v == 0 for v in both)}"
              f" | One-sided: {len(usable)-len(both)} | Neither: {len(results)-len(usable)}"]
    return lines


def save(results, folder, label, settings):
    lines = ["# Metamorphic tests - " + label, "", settings, "",
             "A = original, B = paraphrase. MT1 changes vocabulary. MT2 changes syntax. "
             "Stable is the share of pairs with equal Recall@5, including two misses. "
             "Each query has one labeled reference. Gains and losses are measured from A to B.",
             "", "MT3 compares valid cited chunk IDs, not local source numbers. "
             "One-sided citations score zero. Pairs with no citations are excluded. "
             "The second mean uses only pairs citing on both sides. With one citation "
             "per answer, overlap is binary. Agreement does not prove correctness.",
             "", "```text", *summary(results), "```", "",
             "| Test | ID | Recall change | A citation | B citation | Jaccard |",
             "|---|---|---|---|---|---:|"]
    detail = []
    for row in results:
        a, b = row["original"], row["variant"]
        j = row["jaccard"]
        key = a["query_id"]
        lines.append(f"| {row['group']} | {key} | {row['change']} | "
                     f"{next(iter(cited(a)), '-')} | {next(iter(cited(b)), '-')} | "
                     f"{j if j is not None else 'N/A'} |")
        detail.extend(["", f"## {key}", "", "Reference: " + a["relevant_chunk_ids"][0], ""])
        for side, item in (("A", a), ("B", b)):
            detail += [f"- {side}: {item['query']}",
                       f"- {item['status']} (Recall@5 {item['recall5']:.0%}): {item['answer']}"]
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"metamorphic-{label}.md"
    path.write_text("\n".join(lines + detail) + "\n", encoding="utf-8", newline="\n")
    path.with_suffix(".jsonl").write_text(
        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in results),
        encoding="utf-8", newline="\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--label", choices=["baseline", "optimized"], default="baseline")
    label = parser.parse_args().label
    folder = ROOT / "reports/lab-5/evaluation"
    if any((folder / f"metamorphic-{label}.{ext}").exists() for ext in ("md", "jsonl")):
        parser.error(f"Existing {label} report. Archive both files before repeating this run.")
    from src.retrieval.hybrid import HybridSearch

    gold, original, chunks = load_data()
    validate(gold, original, chunks)
    cases = list(pairs(gold))
    cfg = json.loads((ROOT / "config/settings.json").read_text(encoding="utf-8-sig"))
    engine = HybridSearch(ROOT, cfg)
    if engine.top_k != 5 or engine.size != len(chunks):
        raise ValueError("Expected Top-5 with the gold corpus")
    model = LocalGenerator(cfg)
    settings = (f"{label} | {model.params['model']} | Dense@{engine.dense_k} + "
                f"BM25@{engine.sparse_k} | RRF k={engine.rrf_k} | {len(cases)} pairs")
    results = []
    for group, a, b in cases:
        print(group, a["query_id"], "(A then B)", flush=True)
        results.append(compare(group, *run([a, b], engine, model)))
    save(results, folder, label, settings)
    print("\nWITCHER CODEX - METAMORPHIC TESTS")
    print(settings)
    print(*summary(results), sep="\n")
    print(f"Saved: reports/lab-5/evaluation/metamorphic-{label}.md and .jsonl")


if __name__ == "__main__":
    main()
