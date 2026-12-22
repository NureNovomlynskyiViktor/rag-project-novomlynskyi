# Metamorphic tests - baseline

baseline | qwen2.5:3b | Dense@20 + BM25@20 | RRF k=60 | 10 pairs

A = original, B = paraphrase. MT1 changes vocabulary. MT2 changes syntax. Stable is the share of pairs with equal Recall@5, including two misses. Each query has one labeled reference. Gains and losses are measured from A to B.

MT3 compares valid cited chunk IDs, not local source numbers. One-sided citations score zero. Pairs with no citations are excluded. The second mean uses only pairs citing on both sides. With one citation per answer, overlap is binary. Agreement does not prove correctness.

```text
Test           R@5 A   R@5 B   Stable  Hit/Hit  Miss/Miss  Gain  Loss
MT1            60.0%   60.0%   100.0%       3          2     0     0
MT2            80.0%   80.0%   100.0%       4          1     0     0
All            70.0%   70.0%   100.0%       7          3     0     0
MT3 mean Jaccard (at least one citation): 57.1% (n=7)
MT3 mean Jaccard (both cited): 66.7% (n=6)
Same chunk: 4 | Different: 2 | One-sided: 1 | Neither: 3
```

| Test | ID | Recall change | A citation | B citation | Jaccard |
|---|---|---|---|---|---:|
| MT1 | q006 | both hit | witcher-1891-0000 | witcher-1891-0000 | 1.0 |
| MT1 | q009 | both miss | witcher-38127-0000 | witcher-8692-0000 | 0.0 |
| MT1 | q017 | both hit | - | - | N/A |
| MT1 | q021 | both miss | witcher-2564-0005 | witcher-2564-0003 | 0.0 |
| MT1 | q022 | both hit | witcher-3574-0000 | - | 0.0 |
| MT2 | q002 | both hit | - | - | N/A |
| MT2 | q003 | both hit | witcher-2007-0000 | witcher-2007-0000 | 1.0 |
| MT2 | q008 | both hit | witcher-4701-0000 | witcher-4701-0000 | 1.0 |
| MT2 | q010 | both miss | witcher-20892-0000 | witcher-20892-0000 | 1.0 |
| MT2 | q013 | both hit | - | - | N/A |

## q006

Reference: witcher-1891-0000

- A: What is the nickname of the trail leading to Kaer Morhen?
- accepted (Recall@5 100%): The Witchers Trail [4]
- B: What is the nickname of the path leading to Kaer Morhen?
- accepted (Recall@5 100%): The Killer [2]

## q009

Reference: witcher-8795-0000

- A: Who founded the magical academy on Thanedd Island in 839?
- accepted (Recall@5 0%): Klara Larissa de Winter [2]
- B: Who established the magical academy on Thanedd Island in 839?
- accepted (Recall@5 0%): the Aen Seidhe [1]

## q017

Reference: witcher-8143-0000

- A: What traveling caravan serves as headquarters for the School of the Cat?
- rejected (Recall@5 100%): Insufficient information.
- B: What traveling caravan serves as the main base for the School of the Cat?
- rejected (Recall@5 100%): Insufficient information.

## q021

Reference: witcher-2564-0000

- A: Which two economic activities account for Redania's wealth?
- accepted (Recall@5 0%): trade and agriculture [2]
- B: Which two economic activities account for Redania's prosperity?
- accepted (Recall@5 0%): trade with Novigrad as well as grain exports. [4]

## q022

Reference: witcher-3574-0000

- A: Who elects the King of the Skellige Isles?
- accepted (Recall@5 100%): the jarls of the seven major clans [1]
- B: Who elects the monarch of the Skellige Isles?
- rejected (Recall@5 100%): Insufficient information.

## q002

Reference: witcher-2754-0000

- A: What alias was Ciri's father, Emhyr var Emreis, using when he was with Pavetta?
- rejected (Recall@5 100%): Insufficient information.
- B: When he was with Pavetta, what alias was Ciri's father, Emhyr var Emreis, using?
- rejected (Recall@5 100%): Insufficient information.

## q003

Reference: witcher-2007-0000

- A: What name was Yennefer of Vengerberg given at birth?
- accepted (Recall@5 100%): Janka [1]
- B: What name was given to Yennefer of Vengerberg at birth?
- accepted (Recall@5 100%): Janka [1]

## q008

Reference: witcher-4701-0000

- A: On which bank of the Pontar does Oxenfurt stand?
- accepted (Recall@5 100%): Oxenfurt is a Redanian city located on the northern shore of the Pontar river and southeast of Novigrad. [1]
- B: Oxenfurt stands on which bank of the Pontar?
- accepted (Recall@5 100%): northern [1]

## q010

Reference: witcher-20892-0001

- A: In Family Matters, which room must Geralt investigate to advance the quest even if he skips Tamara's room?
- accepted (Recall@5 0%): Geralt's first stop is the bedrooms as they went missing in the middle of the night. [4]
- B: Even if Geralt skips Tamara's room in Family Matters, which room must he investigate to advance the quest?
- accepted (Recall@5 0%): Geralt's first stop is the bedrooms as they went missing in the middle of the night. [4]

## q013

Reference: witcher-21513-0000

- A: Which herbalist in White Orchard gives Geralt the quest On Death's Bed?
- rejected (Recall@5 100%): Insufficient information.
- B: In White Orchard, which herbalist gives Geralt the quest On Death's Bed?
- rejected (Recall@5 100%): Insufficient information.
