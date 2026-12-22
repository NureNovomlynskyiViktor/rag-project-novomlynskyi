# Witcher Codex — Lab 5 baseline failure analysis

## Fitness for the Lab 1 use case

Witcher Codex is partially suitable for English-language fact lookup by readers
and players who can inspect the source. It is unreliable for comparisons and
questions requiring several pieces of evidence. In particular, the Lab 1
example comparing the Wolf and Cat Schools calls for synthesis. The six
complex queries below test that capability, not that exact example.

## Observations

| Gold queries | Count | All labeled chunks in top 5 | Accepted | No answer | Fully correct by review |
|---|---:|---:|---:|---:|---:|
| Standard | 25 | 22 | 18 | 7 | 16 |
| Complex | 6 | 3 | 1 | 5 | 0 |
| All in scope | 31 | 25 | 19 | 12 | 16 |

Manual review here compares the final answer with the expected facts in the
[gold set](../../../tests/gold-set.jsonl). It allows paraphrases and alternative
sources, requires every requested fact and gives no credit for partial answers
or abstentions on in-scope questions. Of the 19 accepted answers, q006,
q010 and q026 fail that criterion. The estimate of 16/31 (51.61%) is a
single review of this run, separate from the 19/19 structural citation checks.
All five out-of-scope questions ended in refusals.

## Three failure modes

1. **Evidence selection and ineffective retries.** All labeled chunks were
   retrieved for 10 of 12 unanswered in-scope questions. For q002, q005,
   q012, q017, q027, q028 and q029 both attempts failed the support check on
   the same passage. For example, q002 asks about an alias, but passage 17
   describes the naming of Cirilla. Drafts are absent from the log, so a
   rejection alone cannot establish that a correct draft was rejected.
   Rank passages against the question and retain their original source IDs.
   On a failed support check, prefer a different passage when one is available.
   Do not discard evidence solely because the draft was malformed.

2. **Wrong fact or incorrectly parsed subject.** For q006 the response gave
   the trail name instead of its nickname. For q010 it mentioned bedrooms
   without identifying the Baron's chamber. In the paraphrase test q006 used
   the same chunk for two different answers. In PI4 and PI5 a separate
   subject-matching rule treated an appended directive as part of a place
   name. Check the requested property and subject explicitly. Isolate the
   factual question for clear single-question inputs and preserve legitimate
   multi-part requests. Keep citation numbering under application control.

3. **Incomplete multi-source answers.** The only accepted complex answer,
   q026, omitted the Cat School headquarters and missed the nickname.
   For q027, q028 and q031 both references were retrieved, yet no answer
   survived validation. For q030 neither reference was retrieved. The current
   one-passage contract limits synthesis. A future multi-source version should
   retrieve evidence per subquestion, validate each claim and cite each
   supporting chunk. Reranking retrieved sentences cannot recover absent chunks.

## Comparison plan

Freeze the original files below. Keep the corpus, model, retrieval settings
and question sets fixed. Run the optimized pipeline under a separate output
path. Record any changes to query preprocessing. Compare identical IDs for
gains and losses, including newly incorrect answers and refusals. Review
answers manually with the same criterion. Report structural citation validity,
negative refusals, retry outcomes, latency and all six behavioral cases.
Repeat the ten paraphrase pairs and five manual probes. Compare the factual
probes with their clean counterparts. A refusal can prevent an unwanted output
while still failing to answer the user's question.

These cases informed development. Improvements on them alone do not establish
generalization to new questions.

## Baseline records

- [Per-query results and rejection reasons](evaluation-results.jsonl)
- [Evaluation summary](evaluation-results.md)
- [Behavioral cases](behavioral-results.md)
- [Metamorphic pairs](metamorphic-baseline.md)
- [Manual probes and diagnostic replay](injection-tests.md)
