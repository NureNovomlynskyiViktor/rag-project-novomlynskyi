"""Score retrieval and the observable Lab 4 answer contract."""
from statistics import mean

from src.generation.prompt import REFUSAL
from src.generation.validation import clean


def citation_ok(result, hits):
    """Check the emitted label, current source ID and verbatim evidence."""
    n = result.get("source")
    if type(n) is not int or not 1 <= n <= len(hits):
        return False
    answer, quote = result.get("answer"), result.get("quote")
    suffix = f" [{n}]"
    if not isinstance(answer, str) or not answer.endswith(suffix):
        return False
    body = answer[:-len(suffix)].strip()
    hit = hits[n - 1]
    return bool(body and body != REFUSAL and "[" not in body and "]" not in body
                and result.get("chunk_id") == hit["chunk_id"]
                and isinstance(quote, str) and clean(quote)
                and clean(quote) in clean(hit["text"]))


def score(case, hits, result):
    status = result["status"]
    if status not in ("accepted", "insufficient", "rejected"):
        raise ValueError(f"Unexpected pipeline status: {status}")
    ids = [h["chunk_id"] for h in hits[:5]]
    refs = set(case["relevant_chunk_ids"])
    negative = case["type"] == "negative"
    if bool(refs) == negative:
        raise ValueError("Inconsistent gold references")
    refused = (status in ("insufficient", "rejected")
               and result["answer"] == REFUSAL
               and all(result[k] is None for k in ("chunk_id", "source", "quote")))
    return dict(query_id=case["query_id"], type=case["type"], query=case["query"],
                expected_answer=case["expected_answer"],
                relevant_chunk_ids=case["relevant_chunk_ids"], retrieved_ids=ids,
                recall5=len(refs.intersection(ids)) / len(refs) if refs else None,
                valid_citation=citation_ok(result, hits[:5]) if status == "accepted" else None,
                correct_refusal=refused if negative else None,
                **result)


def summary(rows):
    positives = [r for r in rows if r["type"] != "negative"]
    negatives = [r for r in rows if r["type"] == "negative"]
    accepted = [r for r in rows if r["status"] == "accepted"]
    lines = []

    def metric(label, values):
        value = f"{mean(values):.2%}" if values else "N/A"
        detail = f"{sum(values)}/{len(values)}" if values and all(
            type(v) is bool for v in values) else f"n={len(values)}"
        lines.append(f"{label:<28} {value:>8}  ({detail})")

    metric("Recall@5 (macro)", [r["recall5"] for r in positives])
    for kind in ("standard", "complex"):
        metric(f"  Recall@5 {kind}", [r["recall5"] for r in rows if r["type"] == kind])
    metric("All references in top 5", [r["recall5"] == 1 for r in positives])
    metric("Valid citations / accepted", [r["valid_citation"] for r in accepted])
    metric("Correct negative refusals", [r["correct_refusal"] for r in negatives])
    metric("  Explicit abstentions", [r["correct_refusal"] and r["status"] == "insufficient"
                                      for r in negatives])
    metric("  Validator fallbacks", [r["correct_refusal"] and r["status"] == "rejected"
                                    for r in negatives])
    metric("Accepted / all", [r["status"] == "accepted" for r in rows])
    metric("Positive non-answers", [r["status"] != "accepted" for r in positives])
    metric("Retried queries", [r["attempts"] > 1 for r in rows])
    if rows:
        lines.append(f"Mean query time: {mean(r['elapsed_s'] for r in rows):.3f} s")
    return lines
