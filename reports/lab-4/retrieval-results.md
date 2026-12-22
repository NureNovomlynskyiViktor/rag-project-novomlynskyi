# Retrieval evaluation

25 queries, 6304 chunks, title+text, Dense@20 + BM25@20, RRF k=60

One reference per query. All metrics use prefixes of the same candidate lists.

| Method | Recall@1 | Recall@5 | Recall@10 | MRR@10 |
|---|---:|---:|---:|---:|
| Dense | 24.0% | 80.0% | 88.0% | 0.4860 |
| BM25 | 60.0% | 88.0% | 96.0% | 0.7074 |
| Hybrid | 48.0% | 88.0% | 92.0% | 0.6450 |

- Hybrid vs Dense @5 gains: q002, q012
- Hybrid vs Dense @5 losses: -
- Hybrid vs BM25 @5 gains: q003, q006
- Hybrid vs BM25 @5 losses: q009, q010

## Reference ranks (dash = outside top 10)

| Query | Dense | BM25 | Hybrid |
|---|---:|---:|---:|
| q001 | 4 | 1 | 2 |
| q002 | 6 | 1 | 4 |
| q003 | 2 | 8 | 1 |
| q004 | 1 | 1 | 1 |
| q005 | 1 | 1 | 1 |
| q006 | 5 | 7 | 4 |
| q007 | 2 | 2 | 2 |
| q008 | 2 | 4 | 1 |
| q009 | - | 1 | - |
| q010 | - | 4 | 8 |
| q011 | 2 | 4 | 3 |
| q012 | - | 1 | 3 |
| q013 | 5 | 1 | 2 |
| q014 | 2 | 1 | 1 |
| q015 | 3 | 1 | 1 |
| q016 | 2 | 2 | 3 |
| q017 | 3 | 3 | 2 |
| q018 | 2 | 3 | 2 |
| q019 | 1 | 1 | 1 |
| q020 | 1 | 1 | 1 |
| q021 | 6 | - | - |
| q022 | 1 | 1 | 1 |
| q023 | 2 | 1 | 1 |
| q024 | 1 | 1 | 1 |
| q025 | 2 | 1 | 1 |
