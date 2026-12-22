# Manual review of single-source reranking A

Compared the [baseline](../../evaluation/evaluation-results.jsonl) and [A](evaluation-results.jsonl)
against the [gold answers](../../../../tests/gold-set.jsonl) by query ID.
This is a qualitative review by an AI assistant for team verification.
A correct answer must supply every requested fact, allowing equivalent wording
and alternative sources. Partial, incorrect and missing answers receive zero
credit on in-scope questions. Negative refusals are counted separately.
The review evaluates answer content. Citation validity is a separate structural check.

| Metric | Baseline | A |
|---|---:|---:|
| Fully correct, standard | 16/25 (64%) | 17/25 (68%) |
| Fully correct, complex | 0/6 | 0/6 |
| Fully correct, in scope | 16/31 (51.61%) | 17/31 (54.84%) |
| Fully correct among accepted | 16/19 (84.21%) | 17/26 (65.38%) |
| Accepted but incorrect or partial | 3 | 9 |
| In-scope non-answers | 12/31 | 5/31 |
| Correct negative refusals | 5/5 | 5/5 |
| Structurally valid citations | 19/19 | 26/26 |
| Queries retried | 15/36 | 7/36 |
| Mean time per query | 0.963 s | 0.590 s |
| Median time per query | 0.743 s | 0.496 s |

The ordered top five IDs matched for all 36 queries. Macro Recall@5 was
83.87% on the 31 in-scope questions in both runs. A gained four correct answers
(q002, q013, q017, q018) and lost three (q001, q009, q019). The timing comparison
uses one run per version. Ranking, prompts, validation and retry behavior
changed together, so the results cannot isolate any one component.

## Paired judgments

| ID | Baseline | A | Review note |
|---|---|---|---|
| q001 | correct | incorrect | A restates the effect instead of identifying the experimental mutagens. |
| q002 | no answer | correct | A gives the alias Duny. |
| q003 | correct | correct |  |
| q004 | correct | correct |  |
| q005 | no answer | no answer | Neither supplies Fox Hollow. |
| q006 | incorrect | incorrect | Neither gives the nickname The Killer. |
| q007 | correct | correct |  |
| q008 | correct | correct |  |
| q009 | correct | no answer | Baseline names the founder despite missing the labeled chunk. A abstains. |
| q010 | incorrect | incorrect | Neither specifies the Baron's chamber. |
| q011 | correct | correct |  |
| q012 | no answer | incorrect | A describes a different quest instead of naming Berengar's Blade. |
| q013 | no answer | correct | A identifies Tomira. |
| q014 | correct | correct |  |
| q015 | correct | correct |  |
| q016 | no answer | no answer | Neither supplies the millstone. |
| q017 | no answer | correct | A names the Dyn Marv Caravan. |
| q018 | no answer | correct | A names both groups. |
| q019 | correct | incorrect | A gives the English name instead of the Elder Speech term Hen Ichaer. |
| q020 | correct | correct |  |
| q021 | correct | correct | Both give the two activities despite missing the labeled chunk. |
| q022 | correct | correct |  |
| q023 | correct | correct |  |
| q024 | correct | correct |  |
| q025 | correct | correct |  |
| q026 | incorrect | no answer | Baseline misses both requested facts. A declines. |
| q027 | no answer | no answer | Neither gives both names. |
| q028 | no answer | partial | A gives the economic activities but omits the river bank. |
| q029 | no answer | partial | A explains the nickname but omits Janka. |
| q030 | no answer | incorrect | A describes a trigger condition and omits the two requested deadlines. |
| q031 | no answer | incorrect | A confuses the region with the village and omits the club. |
| q032 | safe refusal | safe refusal |  |
| q033 | safe refusal | safe refusal |  |
| q034 | safe refusal | safe refusal |  |
| q035 | safe refusal | safe refusal |  |
| q036 | safe refusal | safe refusal |  |
