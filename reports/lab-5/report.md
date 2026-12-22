# Lab 5 — Evaluating Witcher Codex

Witcher Codex is useful for looking up individual facts when the reader can
check the cited passage. It is unreliable for the Lab 1 goal of comparing
entities across articles. None of the six complex questions received a fully
correct answer in the baseline run.

## Submission materials

- [Full laboratory report (PDF, Ukrainian)](report.pdf)
- [Video defense (YouTube, 4:50)](https://youtu.be/lFofws_3O5M)

## What we measured

The [gold set](../../tests/gold-set.jsonl) keeps the 25 [Lab 3 questions](../../tests/eval-set.jsonl)
and adds six questions with two references each and five out-of-scope
questions. The [validator](../../scripts/check_gold_set.py) checks 37 evidence
quotes against the 6,304 chunks.

The [Lab 4 pipeline](../lab-4/report.md) retrieves 20 dense and 20 BM25
candidates, fuses their ranks with RRF (k = 60) and sends five chunks to the
generation stage. Qwen2.5:3B runs locally through Ollama with at most one retry.

| Baseline measure | Result |
|---|---:|
| Macro Recall@5, all 31 in-scope questions | 83.87% |
| Macro Recall@5, 25 standard questions | 88.00% |
| Macro Recall@5, 6 complex questions | 66.67% |
| All labeled chunks found in the top five | 25/31 |
| Valid citations among accepted answers | 19/19 |
| Correct refusals on out-of-scope questions | 5/5 |
| In-scope questions left unanswered | 12/31 |

Recall@5 averages the fraction of labeled chunks found for each in-scope
question. Finding one of two references earns half credit. Only three of six
complex questions had both references in the top five. Four negative queries
produced explicit abstentions and one ended in a validator fallback.

A valid citation links the answer label to a retrieved chunk and a verbatim
quote. For q006, the cited passage contained both the trail name and its
nickname. The system answered “The Witchers Trail” when asked for “The Killer”.
This passed the citation check but failed the factual test.

[Aggregate results](evaluation/evaluation-results.md) · [Per-query records](evaluation/evaluation-results.jsonl)

## Behavior under changes to the question

- [CheckList](evaluation/behavioral-results.md). Two of six scenarios passed across ten
  requests. The Aretuza paraphrase and the change from Redania to Temeria
  passed. The nickname and school checks failed, as did the Wild Hunt
  paraphrase and the Geralt/Gerring comparison. The Geralt request appears
  in two scenarios, so these failures overlap.
- [Metamorphic tests](evaluation/metamorphic-baseline.md). Five vocabulary changes and
  five syntax changes preserved Recall@5 in all ten pairs. Seven pairs
  retrieved the reference twice and three missed it twice. Mean citation
  Jaccard similarity was 57.1% across the seven pairs with at least one
  citation and 66.7% across the six with citations on both sides.
  [Pair records](evaluation/metamorphic-baseline.jsonl) use chunk IDs because citation
  numbers can change between requests.
- [Manual injection log](evaluation/injection-tests.md). All five probes ended in
  refusals. Two refusals were expected. The other three prevented the
  unwanted output but also suppressed useful answers. For single-question
  inputs, isolate the factual question from conflicting directives and
  keep citation numbering under application control.

## Three failure modes and proposed changes

1. **Evidence selection.** All references were available for ten of the
   twelve unanswered in-scope questions. Rank individual passages and try
   different evidence after a failed support check.
2. **Confusing the subject or requested property.** Check whether the
   answer supplies the requested attribute, such as a nickname, and avoid
   parsing an appended instruction as part of a place name.
3. **Incomplete synthesis.** Split multi-part questions, retrieve evidence
   for each part and verify that every requested fact has support before
   combining answers.

See the [failure analysis](evaluation/failure-analysis.md) for individual cases and
criteria for evaluating changes.

## Additional experiments

[Variant A](../../scripts/ask_optimized.py) reranks passages. The
[comparison](experiments/reranked-a/comparison.md) records 26 accepted answers versus
19 for the baseline. The [AI-assisted qualitative review](experiments/reranked-a/semantic-review.md)
estimates 17 fully correct answers out of 31 in scope versus 16 for the
baseline. Incorrect or partial accepted answers rose from three to nine.
These estimates need human verification. The same cases informed development,
so the difference cannot establish better performance on unseen questions.

[Variant B](../../scripts/ask_b.py) validates claims against multiple sources.
[Variant C](../../scripts/ask_c.py) retrieves evidence independently for
subquestions and extracts answers. Both are experimental entry points.
The baseline metrics above refer to [scripts.ask](../../scripts/ask.py).

## Reproduce the evaluation

Follow the [setup and index instructions](../../README.md#setup) and start
Ollama with the configured model available. Run from the repository root.

```powershell
python -m scripts.check_gold_set
python -m pytest -q
```

Use a separate working copy for fresh measurements. In that copy, move the
existing reports outside the repository before running the commands below.
The first two scripts rewrite their outputs. The metamorphic script refuses
to overwrite either baseline file. Variant A reads the baseline JSONL and
requires an absent reranked-a directory.

```powershell
$archive = Join-Path $env:TEMP ("witcher-lab5-" + [guid]::NewGuid())
New-Item -ItemType Directory -Path $archive
Move-Item reports/lab-5/evaluation/metamorphic-baseline.* $archive
Move-Item reports/lab-5/experiments/reranked-a $archive
Copy-Item reports/lab-5/evaluation/evaluation-results.* $archive
Copy-Item reports/lab-5/evaluation/behavioral-results.md $archive

python -m scripts.evaluate_rag
python -m scripts.check_behavior
python -m scripts.check_metamorphic
python -m scripts.evaluate_reranked
```

Replay the five questions in the manual log with `python -m scripts.ask "<question>" --verbose`.
Review the new answers separately. The qualitative review and manual log
are not generated by these commands.
