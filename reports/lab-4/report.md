# Witcher Codex — Lab 4. Hybrid retrieval and local answer generation

The [command-line application](../../scripts/ask.py) answers English questions
using 6,304 chunks from 1,500 Witcher Wiki articles. On the 25 labeled queries,
hybrid search retrieved the reference in the first five results 22 times.
BM25 reached the same total on a different set of questions.

## Submission materials

- [Full laboratory report (PDF, Ukrainian)](report.pdf)
- [Video defense (YouTube, 4:25)](https://youtu.be/UrGPnXJfwx0)

## From question to context

1. [Dense search](../../src/retrieval/dense.py) embeds the question with
   `sentence-transformers/all-MiniLM-L6-v2` and retrieves 20 candidates from
   the title-aware Chroma collection `witcher_codex_title` using cosine distance.
2. [BM25](../../src/retrieval/sparse.py) indexes the same titles and texts
   in memory. It normalizes case, accents, punctuation and English possessives
   and returns up to 20 lexical matches.
3. [Reciprocal rank fusion](../../src/retrieval/hybrid.py) merges candidates
   by chunk ID. Each list contributes `1 / (60 + rank)` with ranks starting
   at one. An absent chunk contributes zero for that list. Ties are resolved
   by the better individual rank and then by chunk ID. The first five chunks
   supply the context.

## Answer and citation checks

Ollama runs `qwen2.5:3b` locally with temperature 0 and a 4,096-token context
window. The [validator](../../src/generation/validation.py) splits the five
chunks into numbered passages. The model returns an answer and an
`evidence_id` in JSON. Zero signals insufficient information.

For a positive ID, the program resolves the passage to a chunk in this
request and checks that the evidence occurs in its text. For English capital
and population questions matching a specific pattern, an additional rule
requires the subject and property in the same sentence. The same model then
classifies the answer against the question and passage as `supported`,
`unrelated` or `unsupported`. Only a supported answer receives a citation.
The displayed number refers to the chunk's position in the fused list.

A failed validation allows one retry with feedback. A voluntary refusal
(`insufficient`) and exhausted attempts (`rejected`) both produce
`Insufficient information.` without a citation. The CLI reports service
errors separately.

## Retrieval results

The [evaluation set](../../tests/eval-set.jsonl) contains 25 queries across
nine categories and one reference chunk per query. Recall@k counts the
fraction of references in the first k results. MRR@10 averages reciprocal
ranks with zero for a miss.

| Method | Recall@1 | Recall@5 | Recall@10 | MRR@10 |
|---|---:|---:|---:|---:|
| Dense | 24% | 80% | 88% | 0.4860 |
| BM25 | 60% | 88% | 96% | 0.7074 |
| Hybrid | 48% | 88% | 92% | 0.6450 |

BM25 led on first-place hits, Recall@10 and MRR@10. At five results, fusion
recovered q002 and q012 relative to dense search without losing any hits.
Relative to BM25 it gained q003 and q006 and lost q009 and q010.
[Per-query ranks](retrieval-results.md) show these differences.

In the [five-question comparison](retriever-comparison.md), replacing
“located” with “situated” moved the Aretuza reference from eighth to third
in BM25. Dense search ranked it first for both wordings.

## Seven end-to-end examples

The ranks below refer to the chunk cited in the final answer. A dash means
the chunk was outside that method's top 20 or the system cited no source.
The [full run](rag-examples.md) records the seven questions, all 35 candidate
positions, scores, source links, answers and supporting passages.

| Topic | Dense | BM25 | RRF rank | Status | Attempts | Final answer |
|---|---:|---:|---:|---|---:|---|
| Aretuza | 1 | 8 | 2 | accepted | 2 | Aretuza was a magical academy for young ladies situated next to Garstang palace on Thanedd Island [2] |
| Bloody Baron | 2 | 1 | 1 | accepted | 1 | his missing wife (Anna) and daughter (Tamara) [1] |
| Wild Hunt name | 3 | 4 | 3 | accepted | 1 | The Wild Hunt, or Wraiths of Mörhogg as they are called in Skellige [3] |
| Wild Hunt leader | - | 1 | 5 | accepted | 1 | Eredin Bréacc Glas, also dubbed Sparrowhawk by the unicorns, was an Aen Elle elf and commander of an elven cavalry known as the Wild Hunt. [5] |
| Wolf School | 1 | 1 | 1 | accepted | 1 | Kaer Morhen [1] |
| Aerondight | 8 | 5 | 3 | accepted | 1 | Aerondight is a Relic silver sword which deals increased damage with each blow it lands in a fight. [3] |
| Ukraine | - | - | - | insufficient | 1 | Insufficient information. |

Six answers agreed with the displayed evidence on manual review. The
remaining question produced the expected refusal. Three cases illustrate
why the final answer needs a separate check.

- **Aretuza.** The first draft selected passage 14 about the hall. The retry
  used a passage identifying Thanedd Island in the same second-ranked chunk.
- **Leader of the Wild Hunt.** The cited Eredin article ranked first in BM25
  and fell outside the dense top 20. It reached fifth after fusion.
- **Capital of Ukraine.** Both methods ranked a Gerring of Kharkiv chunk
  first. Its trivia mentioned Ukraine but did not identify its capital.
  An early draft answered with a fact about Kharkiv and cited Maribor.
  The final run abstained on the first attempt.

## Limitations

The seven examples were used during development. They illustrate behavior
and cannot establish an independent accuracy estimate. The 25-query set
also informed earlier configuration choices. Its single reference can omit
valid alternatives. For Aerondight, the answer cited the quest *There Can Be
Only One* even though two sword article chunks ranked higher.

The validator allows a single supporting passage, which limits questions
requiring synthesis. The same model drafts and checks the answer, so both
calls can share an error. The extra lexical rule covers only selected
English phrasings.

## Reproduction

Follow the [setup and title-aware index instructions](../../README.md)
from the repository root. Retrieval evaluation does not require Ollama.
The comparison and evaluation commands regenerate their Markdown tables.

```powershell
python -m scripts.check_eval_set
python -m scripts.compare_retrievers
python -m scripts.evaluate_retrieval
python -m pytest -q
```

Start Ollama with the model installed. These commands exercise the CLI
and run the eight diagnostic questions.

```powershell
python -m scripts.ask "Where was the magical academy of Aretuza located?" --verbose
python -m scripts.ask "Who was the leader of the Wild Hunt?" --json | ConvertFrom-Json
python -m scripts.check_generation --sources
```

To refresh the seven examples, run `python -m scripts.demo_rag --replace`.
This overwrites the committed example report. Omit `--replace` if the
output file does not exist. The recorded test run passed 156 tests with
two ChromaDB deprecation warnings.
