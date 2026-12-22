"""Witcher Codex B: interactive batch or isolated gold-set evaluation."""
import argparse
from contextlib import redirect_stdout
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from time import perf_counter

from scripts.check_gold_set import load_data, read_rows, validate
from scripts.evaluate_reranked import align, changes
from src.evaluation.rag import summary
from src.generation.generator import LocalGenerator
from src.generation.multisource import citations_ok, generate_b
from src.generation.prompt import REFUSAL
from src.retrieval.hybrid import HybridSearch

ROOT = Path(__file__).resolve().parents[1]


def ask(engine, model, question):
    start = perf_counter()
    hits = engine.search(question)
    result = generate_b(model, engine.dense, question, hits)
    elapsed = perf_counter() - start
    if result["status"] == "accepted" and not citations_ok(result, hits):
        raise ValueError("Invalid citation")
    sources = [dict(number=i, chunk_id=h["chunk_id"], title=h["metadata"]["title"],
                    url=h["metadata"]["source_url"]) for i, h in enumerate(hits, 1)]
    return dict(query=question, sources=sources, elapsed_s=round(elapsed, 6),
                valid_citation=citations_ok(result, hits) if result["status"] == "accepted" else None,
                **result)


def display(r, verbose):
    print("\nQuestion:", r["query"])
    print("Answer:", r["answer"])
    print(f"Status: {r['status']} | Attempts: {r['attempts']} | Model calls: {r['model_calls']}")
    for c in r["claims"]:
        s = r["sources"][c["source"]-1]
        print(f"[{s['number']}] {s['title']} | {s['chunk_id']} | {s['url']}")
        print("Evidence:", c["quote"])
    if verbose:
        print("Factual query:", r["factual_query"])
        for i, step in enumerate(r["evidence_trace"], 1):
            print(f"Attempt {i} | {step['available']} candidates | "
                  f"selected IDs: {[p['id'] for p in step['selected']]}")
            print("Review:", step.get("verdict", "-"))
            if i <= len(r["errors"]):
                print("Rejected:", r["errors"][i-1])
    print(f"Time: {r['elapsed_s']:.3f} s")


def measure(case, r):
    ids = [s["chunk_id"] for s in r["sources"]]
    refs = set(case["relevant_chunk_ids"])
    refusal = r["status"] in ("insufficient", "rejected") and not r["claims"] and r["answer"] == REFUSAL
    return dict(r, query_id=case["query_id"], type=case["type"],
                expected_answer=case["expected_answer"], retrieved_ids=ids,
                relevant_chunk_ids=case["relevant_chunk_ids"],
                recall5=len(refs.intersection(ids[:5])) / len(refs) if refs else None,
                correct_refusal=None if refs else refusal)


def report(old, a, b, settings):
    lines = ["# Witcher Codex - B", "", settings, "",
             "Gold labels are used after generation. Recall is macro-averaged over "
             "in-scope questions. Valid citation means all claim labels, chunk IDs "
             "and quotes match the retrieved sources. Review content manually. "
             "Attempts are pipeline rounds, each with up to three model calls. "
             "Timing excludes initialization and includes retries.", ""]
    for name, rows in [("Baseline", old), ("A", a), ("B", b)]:
        lines += ["## " + name, "", "```text", *summary(rows), "```", ""]
    lines += ["## Changes from A to B", "", "```text", *changes(a, b), "```", "",
              "## Review", "", "| ID | Expected | Baseline | A | B |",
              "|---|---|---|---|---|"]
    for x, y, z in zip(old, a, b, strict=True):
        cells = [z["query_id"], z["expected_answer"], x["answer"], y["answer"], z["answer"]]
        lines.append("| " + " | ".join(" ".join(c.split()).replace("|", "&#124;")
                                       for c in cells) + " |")
    return "\n".join(lines) + "\n"


def evaluate(engine, model, folder):
    target = folder / "experiments" / "multisource-b"
    if target.exists():
        raise FileExistsError(f"Existing run preserved: {target}")
    cases, originals, chunks = load_data()
    validate(cases, originals, chunks)
    if engine.top_k != 5 or engine.size != len(chunks):
        raise ValueError("Expected matching corpus and top_k=5")
    old, a = [align(cases, list(read_rows(d / "evaluation-results.jsonl")))
              for d in (folder / "evaluation", folder / "experiments" / "reranked-a")]
    rows = []
    for c in cases:
        r = measure(c, ask(engine, model, c["query"]))
        rows.append(r)
        print(c["query_id"], r["status"], r["model_calls"], "calls", flush=True)
    settings = (f"{model.params['model']} | Dense@{engine.dense_k} + BM25@{engine.sparse_k} "
                f"| RRF k={engine.rrf_k} | {len(rows)} queries")
    with TemporaryDirectory(dir=target.parent) as tmp:
        stage = Path(tmp) / target.name
        stage.mkdir()
        (stage / "comparison.md").write_text(report(old, a, rows, settings),
                                              encoding="utf-8", newline="\n")
        (stage / "evaluation-results.jsonl").write_text(
            "".join(json.dumps(r, ensure_ascii=False, allow_nan=False)+"\n" for r in rows),
            encoding="utf-8", newline="\n")
        stage.rename(target)
    print("\nWITCHER CODEX - MULTISOURCE B")
    print(settings)
    print(*summary(rows), "Changes vs A", *changes(a, rows), sep="\n")
    print("Answers citing multiple chunks:", sum(
        len({c["chunk_id"] for c in r["claims"]}) > 1 for r in rows))
    print("Saved:", target)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("questions", nargs="*")
    mode = parser.add_mutually_exclusive_group()
    for name in ("verbose", "json", "evaluate"):
        mode.add_argument("--" + name, action="store_true")
    args = parser.parse_args(argv)
    if args.evaluate == bool(args.questions) or any(not q.strip() for q in args.questions):
        parser.error("Supply questions or --evaluate")
    cfg = json.loads((ROOT / "config/settings.json").read_text(encoding="utf-8-sig"))
    with redirect_stdout(sys.stderr):
        engine = HybridSearch(ROOT, cfg)
        model = LocalGenerator(cfg)
    if args.evaluate:
        evaluate(engine, model, ROOT / "reports/lab-5")
    for q in args.questions:
        with redirect_stdout(sys.stderr):
            row = ask(engine, model, q.strip())
        if args.json:
            row.pop("evidence_trace")
            print(json.dumps(row, allow_nan=False))
        else:
            display(row, args.verbose)
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    raise SystemExit(main())
