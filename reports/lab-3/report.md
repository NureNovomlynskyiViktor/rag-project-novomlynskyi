# Witcher Codex — Lab 3. Dense retrieval

## Submission materials

- [Full laboratory report (PDF, Ukrainian)](report.pdf)
- [Video defense (YouTube, 4:58)](https://youtu.be/5xYlHMkAGmA)

## Corpus and model

The English corpus contains 1,500 documents and 6,304 chunks. The original Lab 2 release had 6,306 chunks. During retrieval review, we identified journal sections hidden inside formatting tags. After fixing the section filter, we repeated quota-based selection. The Volunteer fell below the selection cutoff and Whatsoever a Man Soweth... entered the corpus. All 25 reference chunks retained their IDs and text.

We chose sentence-transformers/all-MiniLM-L6-v2 for its compact 384-dimensional vectors and compatibility with the tokenizer used for chunking. Its 256-token limit accommodated both input formats. We used the pretrained model without fine-tuning on an RTX 3060 Ti, with batches of 64 and unit-normalized float32 vectors.

## Persistent Chroma indexes

The baseline encodes chunk text. The second variant prepends the article title and a newline before encoding. Both store the original chunk text, ID and source metadata. Queries use the same model without a title prefix. Both indexes use HNSW with cosine distance. The CLI reports similarity as one minus distance.

| Measurement | Text | Title + text |
|---|---:|---:|
| Vectors × dimensions | 6,304 × 384 | 6,304 × 384 |
| Maximum tokens including special tokens | 223 | 235 |
| Truncated chunks | 0 | 0 |
| Matrix size (MiB) | 9.23 | 9.23 |
| Tokenization, encoding and checks (s) | 5.96 | 6.02 |
| Client initialization and insertion (s) | 14.73 | 18.08 |
| Index on disk (MiB) | 60.93 | 60.90 |

Both collections passed verification after reopening. Timings describe one local run.

## Evaluation

The [evaluation set](../../tests/eval-set.jsonl) contains 25 queries across nine categories, each with one reference chunk. Recall@k is the fraction of queries whose reference appears in the first k results. MRR@10 averages the reciprocal reference rank, with zero for misses. Shared@10 counts neighbors shared with exhaustive cosine search over the same vectors.

| Search | Recall@1 | Recall@5 | Recall@10 | MRR@10 | Shared@10 |
|---|---:|---:|---:|---:|---:|
| Exact text | 32% | 68% | 84% | 0.4803 | — |
| HNSW text | 32% | 68% | 84% | 0.4803 | 249/250 |
| Exact title + text | 24% | 80% | 88% | 0.4793 | — |
| HNSW title + text | 24% | 80% | 88% | 0.4860 | 248/250 |

For top-five retrieval, adding titles increased reference hits from 17 to 20. Top-one hits fell from eight to six. We selected title + text for the five-chunk context. Queries q009, q010 and q012 still missed the top ten even under exact search with titles. Increasing the search budget alone cannot fix their exact rankings.

The same small set informed configuration selection and evaluation. Each query changes recall by four percentage points. Other answer-bearing chunks receive no credit.

## HNSW search budget

The [experiment table](hnsw-results.md) compares ef_search values 10, 25, 50, 100 and 200 using cached title-aware vectors. Each trial builds a separate in-memory cosine index with ef_construction 100 and max_neighbors 16. Graph construction can introduce variation. The timing covers the local top-ten query call returning IDs and distances, excluding encoding and index construction. One warm-up pass precedes five timed passes over 25 queries, for 125 measurements per setting. The primary selection criterion is Recall@5, followed by Recall@10 and median latency.

Among the five trials, `ef_search=200` gave the highest Recall@5 (20/25) and Recall@10 (22/25), with MRR@10 of 0.4860. Median query time rose from 0.322 ms at 10 to 0.641 ms at 200. Compared with 50, setting 200 retrieved one additional reference at each cutoff and added 0.257 ms to the median.

Recall dipped at 100 even though the overlap with exact top-ten neighbors increased from 241 to 242 out of 250. Shared@10 counts all matching neighbors, while recall tracks a single labeled chunk per query. Independent graph builds limit what we can attribute to the search budget alone.

We recommend 200 for recall-focused trials on this corpus. The benchmark left the persistent indexes unchanged. The persistent title index already matched the best trial on both recall measures and MRR@10. This experiment therefore provides no evidence of a further recall gain over that index.

## Example searches

| Query topic | Answer | Rank | Cosine similarity |
|---|---|---:|---:|
| Location of Aretuza | Thanedd Island | 1 | 0.5920 |
| Skellige name for the Wild Hunt | Wraiths of Mörhogg | 3 | 0.5925 |
| Family members sought by the Bloody Baron | Anna and Tamara | 2 | 0.6189 |

These demonstrations are separate from the 25 evaluation queries.

## Reproduction

Run from the repository root with dependencies installed and the processed corpus available. Build each persistent index once in an unused target directory. For existing indexes use the verification commands.

```powershell
python -m scripts.check_eval_set
python -m scripts.encode_chunks
python -m scripts.encode_chunks --with-title
python -m scripts.build_index
python -m scripts.build_index --with-title
python -m scripts.build_index --verify-only
python -m scripts.build_index --with-title --verify-only
python -m scripts.evaluate_persistent
python -m scripts.benchmark_hnsw
python -m scripts.search "Where was the magical academy of Aretuza located?" --with-title
python -m pytest -q
```
