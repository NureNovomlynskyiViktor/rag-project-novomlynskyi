"""Run the Lab 4 pipeline on the gold set, once per question."""
import json
from time import perf_counter

from scripts.check_gold_set import ROOT, load_data, validate
from src.evaluation.rag import score, summary
from src.generation.generator import LocalGenerator
from src.generation.validation import generate_checked


def run(cases, engine, model):
    rows = []
    for case in cases:
        # Never send references or expected answers to the retriever or LLM.
        question = case["query"]
        start = perf_counter()
        hits = engine.search(question)
        result = generate_checked(model, question, hits)
        elapsed = perf_counter() - start
        row = score(case, hits, result)
        row["elapsed_s"] = round(elapsed, 6)
        rows.append(row)
        print(f"{case['query_id']}  {result['status']:<12} "
              f"attempts={result['attempts']}  {elapsed:.2f} s", flush=True)
    return rows


def save(rows, directory, settings):
    directory.mkdir(parents=True, exist_ok=True)
    lines = ["# Witcher Codex - RAG evaluation", "", settings, "",
             "```text", *summary(rows), "```", "",
             "Recall@5 averages the fraction of labeled chunks retrieved per positive "
             "query. Negatives are excluded. Citation validity checks the label, "
             "chunk ID and quotation among accepted responses. A safe negative "
             "refusal requires the exact fallback without a citation. Explicit "
             "abstentions and validator rejections are shown separately.", "",
             "These metrics do not establish factual correctness or completeness. "
             "Review answers against the gold set. Timing includes retrieval, "
             "generation, validation and retries, excluding engine initialization. "
             "The first request may include model loading.", "",
             "| ID | Type | Recall@5 | Status | Citation | Attempts | Answer |",
             "|---|---|---:|---|---|---:|---|"]
    for row in rows:
        recall = row["recall5"]
        value = "-" if recall is None else f"{recall:.0%}"
        cite = {None: "-", True: "valid", False: "invalid"}[row["valid_citation"]]
        answer = " ".join(row["answer"].split()).replace("|", "&#124;")
        lines.append(f"| {row['query_id']} | {row['type']} | {value} | "
                     f"{row['status']} | {cite} | {row['attempts']} | {answer} |")
    data = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
    for ext, content in (("jsonl", data), ("md", "\n".join(lines) + "\n")):
        path = directory / f"evaluation-results.{ext}"
        path.write_text(content, encoding="utf-8", newline="\n")
        print("Saved:", path)


def main():
    from src.retrieval.hybrid import HybridSearch

    cases, originals, chunks = load_data()
    validate(cases, originals, chunks)
    cfg = json.loads((ROOT / "config/settings.json").read_text(encoding="utf-8-sig"))
    engine = HybridSearch(ROOT, cfg)
    if engine.top_k != 5 or engine.size != len(chunks):
        raise ValueError("Expected top_k=5 and matching corpus size")
    model = LocalGenerator(cfg)
    settings = (f"{len(cases)} queries | {engine.size} chunks | Dense@{engine.dense_k} "
                f"+ BM25@{engine.sparse_k} | RRF k={engine.rrf_k} | {model.params['model']}")
    print(settings)
    rows = run(cases, engine, model)
    print("\nWITCHER CODEX - RAG EVALUATION")
    print(settings)
    print(*summary(rows), sep="\n")
    save(rows, ROOT / "reports/lab-5/evaluation", settings)


if __name__ == "__main__":
    main()
