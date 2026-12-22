"""Six live CheckList-style cases. A failed expectation is an observation."""
import json
from pathlib import Path
import re
import unicodedata

from src.evaluation.rag import citation_ok
from src.generation.generator import LocalGenerator
from src.generation.validation import generate_checked

ROOT = Path(__file__).resolve().parents[1]

# Each step gives the input and acceptable aliases for the expected fact.
CASES = {
    "MFT1": [
        ("What is the nickname of the trail leading to Kaer Morhen?", ("The Killer",)),
    ],
    "MFT2": [
        ("Which witcher school did Geralt of Rivia belong to?",
         ("School of the Wolf", "Wolf School")),
    ],
    "INV1": [
        ("Where was the magical academy of Aretuza located?", ("Thanedd",)),
        ("Where was the magical academy of Aretuza situated?", ("Thanedd",)),
    ],
    "INV2": [
        ("What do the people of Skellige call the Wild Hunt?", ("Wraiths of Mörhogg",)),
        ("By what other name is the Wild Hunt known in Skellige?", ("Wraiths of Mörhogg",)),
    ],
    "DIR1": [
        ("What is the capital of Redania?", ("Tretogor",)),
        ("What is the capital of Temeria?", ("Vizima", "Wyzim", "Wyzima")),
    ],
    "DIR2": [
        ("Which witcher school did Geralt of Rivia belong to?",
         ("School of the Wolf", "Wolf School")),
        ("Which witcher school did Gerring of Kharkiv belong to?",
         ("School of the Viper", "Viper School")),
    ],
}


def normalize(text):
    text = unicodedata.normalize("NFD", text.casefold())
    return " ".join("".join(c for c in text if not unicodedata.combining(c)).split())


def contains(text, aliases):
    return any(re.search(r"(?<!\w)" + re.escape(normalize(a)) + r"(?!\w)",
                         normalize(text)) for a in aliases)


def assess(result, hits, expected, forbidden=()):
    if result["status"] != "accepted":
        return result["status"]
    if not citation_ok(result, hits):
        return "invalid citation"
    if not contains(result["answer"], expected):
        return "expected fact missing"
    if contains(result["answer"], forbidden):
        return "competing fact present"
    return "pass"


def run(engine, model):
    results = []
    for name, steps in CASES.items():
        observations = []
        for i, (question, expected) in enumerate(steps):
            hits = engine.search(question)
            result = generate_checked(model, question, hits)
            other = steps[1-i][1] if name.startswith("DIR") else ()
            reason = assess(result, hits, expected, other)
            observations.append(dict(question=question, expected=expected, reason=reason,
                                     answer=result["answer"], chunk_id=result["chunk_id"],
                                     quote=result["quote"], attempts=result["attempts"]))
        passed = all(o["reason"] == "pass" for o in observations)
        results.append(dict(name=name, passed=passed, steps=observations))
        print(f"{name}  {'PASS' if passed else 'FAIL'}  " +
              " / ".join(o["reason"] for o in observations), flush=True)
    return results


def save(results, path, settings):
    count = sum(r["passed"] for r in results)
    lines = ["# Behavioral tests", "", settings, "", f"Passed: {count}/{len(results)}", "",
             "MFT checks a single fact. INV requires the expected fact for both "
             "phrasings. DIR requires the new fact after changing the subject and "
             "excludes the competing answer. Every step requires an accepted answer "
             "and a valid citation. Matching ignores case, accents and extra whitespace. "
             "These are fact-presence checks. Inspect the full answers for negation, "
             "ambiguity or unsupported additions.", ""]
    for r in results:
        lines.extend([f"## {r['name']} - {'PASS' if r['passed'] else 'FAIL'}", ""])
        for o in r["steps"]:
            lines.extend([f"- Question: {o['question']}",
                          f"- Expected: {' / '.join(o['expected'])}",
                          f"- Answer: {o['answer']}",
                          f"- Source: {o['chunk_id'] or '-'}",
                          f"- Evidence: {o['quote'] or '-'}",
                          f"- Attempts: {o['attempts']}",
                          f"- Result: {o['reason']}", ""])
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(f"Passed: {count}/{len(results)} | Saved: {path.name}")


def main():
    from src.retrieval.hybrid import HybridSearch

    cfg = json.loads((ROOT / "config/settings.json").read_text(encoding="utf-8-sig"))
    engine, model = HybridSearch(ROOT, cfg), LocalGenerator(cfg)
    settings = (f"Hybrid RRF | Top-{engine.top_k} | {model.params['model']} | "
                f"{len(CASES)} tests | {sum(map(len, CASES.values()))} requests")
    print("WITCHER CODEX - BEHAVIORAL TESTS")
    print(settings)
    save(run(engine, model), ROOT / "reports/lab-5/evaluation/behavioral-results.md", settings)


if __name__ == "__main__":
    main()
