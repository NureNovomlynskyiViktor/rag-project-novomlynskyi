"""Compare the experimental single-source generator with the recorded baseline."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

from scripts.check_gold_set import ROOT, load_data, validate, read_rows
from scripts.evaluate_rag import save
from src.evaluation.rag import score, summary
from src.generation.generator import LocalGenerator
from src.generation.reranked import LIMIT, generate_reranked
from src.retrieval.hybrid import HybridSearch


def align(cases, rows):
    index = {r["query_id"]: r for r in rows}
    if len(index) != len(rows) or set(index) != {c["query_id"] for c in cases}:
        raise ValueError("Baseline IDs differ from gold set or contain duplicates")
    ordered = []
    for case in cases:
        row = index[case["query_id"]]
        for key in ("query", "expected_answer", "type", "relevant_chunk_ids"):
            if row[key] != case[key]:
                raise ValueError(f"Baseline mismatch: {case['query_id']} {key}")
        ordered.append(row)
    return ordered


def run(cases, engine, model):
    rows = []
    for case in cases:
        question = case["query"]
        start = perf_counter()
        hits = engine.search(question)
        result = generate_reranked(model, engine.dense, question, hits)
        elapsed = perf_counter() - start
        row = score(case, hits, result)
        row["elapsed_s"] = round(elapsed, 6)
        rows.append(row)
        print(f"{row['query_id']}  {row['status']:<12} attempts={row['attempts']}  "
              f"{elapsed:.2f} s", flush=True)
    return rows


def changes(old, new):
    pairs = list(zip(old, new, strict=True))
    checks = {
        "Changed top-5 IDs or order": lambda a, b: a["retrieved_ids"] != b["retrieved_ids"],
        "Changed Recall@5": lambda a, b: a["recall5"] != b["recall5"],
        "Newly accepted": lambda a, b: a["status"] != "accepted" == b["status"],
        "No longer accepted": lambda a, b: a["status"] == "accepted" != b["status"],
        "Negative refusal failures": lambda a, b: b["correct_refusal"] is False,
        "Invalid citations": lambda a, b: b["valid_citation"] is False,
    }
    return [name + ": " + (", ".join(a["query_id"] for a, b in pairs if check(a, b)) or "-")
            for name, check in checks.items()]


def comparison(old, new, settings):
    def cell(s):
        return " ".join(s.split()).replace("|", "&#124;")

    lines = ["# Baseline vs reranked A", "", settings, "",
             "The same labeled questions are used for both runs. Each column shows "
             "the final answer. Acceptance and citation format are not semantic grades. "
             "Review each requested fact against the expected answer. Allow synonyms "
             "and alternative evidence. The first call may include model loading.", "",
             "## Baseline", "", "```text", *summary(old), "```", "",
             "## Reranked A", "", "```text", *summary(new), "", *changes(old, new), "```", "",
             "## Manual review", "",
             "| ID | Expected | Baseline | Reranked A |", "|---|---|---|---|"]
    for a, b in zip(old, new, strict=True):
        lines.append(f"| {b['query_id']} | {cell(b['expected_answer'])} | "
                     f"{cell(a['answer'])} | {cell(b['answer'])} |")
    return "\n".join(lines) + "\n"


def main():
    reports = ROOT / "reports/lab-5"
    target = reports / "experiments" / "reranked-a"
    if target.exists():
        raise FileExistsError(f"Preserving existing run: {target}")
    cases, originals, chunks = load_data()
    validate(cases, originals, chunks)
    old = align(cases, list(read_rows(reports / "evaluation" / "evaluation-results.jsonl")))
    cfg = json.loads((ROOT / "config/settings.json").read_text(encoding="utf-8-sig"))
    engine = HybridSearch(ROOT, cfg)
    if engine.size != len(chunks) or engine.top_k != 5:
        raise ValueError("Expected matching corpus and top_k=5")
    model = LocalGenerator(cfg)
    settings = (f"{len(cases)} queries | Dense@{engine.dense_k} + BM25@{engine.sparse_k} "
                f"| RRF k={engine.rrf_k} | Top-{LIMIT} passages | {model.params['model']}")
    rows = run(cases, engine, model)
    target.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=target.parent) as tmp:
        folder = Path(tmp) / "reranked-a"
        save(rows, folder, settings)
        (folder / "comparison.md").write_text(comparison(old, rows, settings),
                                              encoding="utf-8", newline="\n")
        folder.rename(target)
    print("\nWITCHER CODEX - RERANKED A")
    print(settings)
    print(*summary(rows), *changes(old, rows), sep="\n")
    print("Final reports:", target)


if __name__ == "__main__":
    main()
