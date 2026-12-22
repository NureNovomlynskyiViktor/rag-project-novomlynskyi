# Dense and BM25 retrieval

6304 chunks, title + text. Ranks in top 10 (1 is best). A miss means the specified chunk was absent. Other chunks may also answer the question.

## Five examples

| Question | Reference | Dense | BM25 |
|---|---|---:|---:|
| Where was the magical academy of Aretuza located? | `witcher-8795-0000` | 1 | 8 |
| What do the people of Skellige call the Wild Hunt? | `witcher-3784-0000` | 3 | 4 |
| Who did the Bloody Baron ask Geralt to find in exchange for information about Ciri? | `witcher-20892-0000` | 2 | 1 |
| Where was the School of the Wolf headquartered? | `witcher-9242-0000` | 1 | 1 |
| What kind of sword is Aerondight? | `witcher-3565-0000` | 1 | 2 |

## Aretuza wording check (outside the five examples)

Where was the magical academy of Aretuza situated? Dense rank: 1. BM25 rank: 3.

## Ranked results

### Where was the magical academy of Aretuza located?

Reference: `witcher-8795-0000`

**Dense (similarity)**

1. Aretuza — `witcher-8795-0000` (0.5920)
2. Aretuza — `witcher-8795-0001` (0.5101)
3. Ban Ard Academy — `witcher-38127-0002` (0.4975)
4. Gallery of Glory — `witcher-118752-0000` (0.4946)
5. Tissaia de Vries — `witcher-4482-0000` (0.4920)
6. Aretuza — `witcher-8795-0002` (0.4846)
7. Ban Ard Academy — `witcher-38127-0004` (0.4799)
8. Thanedd Island — `witcher-8692-0000` (0.4618)
9. Ban Ard Academy — `witcher-38127-0000` (0.4392)
10. Loxia — `witcher-8793-0001` (0.4367)

**BM25 (bm25_score)**

1. Ban Ard Academy — `witcher-38127-0006` (27.6452)
2. Ban Ard Academy — `witcher-38127-0000` (27.4312)
3. Tissaia de Vries — `witcher-4482-0000` (27.1117)
4. Thanedd Island — `witcher-8692-0000` (23.9862)
5. Gallery of Glory — `witcher-118752-0000` (23.5916)
6. Ban Ard Academy — `witcher-38127-0002` (22.8128)
7. Ban Ard Academy — `witcher-38127-0001` (22.7382)
8. Aretuza — `witcher-8795-0000` (22.5950)
9. Imperial Academy — `witcher-9988-0000` (22.1255)
10. Tissaia de Vries — `witcher-4482-0003` (21.8827)

### What do the people of Skellige call the Wild Hunt?

Reference: `witcher-3784-0000`

**Dense (similarity)**

1. Wild Hunt — `witcher-3784-0005` (0.6364)
2. Wild Hunt — `witcher-3784-0004` (0.6176)
3. Wild Hunt — `witcher-3784-0000` (0.5925)
4. Skellige — `witcher-3574-0008` (0.5905)
5. Wild Hunt — `witcher-3784-0031` (0.5831)
6. Wild Hunt — `witcher-3784-0028` (0.5686)
7. Hound of the Wild Hunt — `witcher-21434-0000` (0.5682)
8. Wild Hunt — `witcher-3784-0001` (0.5596)
9. Wild Hunt — `witcher-3784-0006` (0.5592)
10. Wild Hunt — `witcher-3784-0030` (0.5521)

**BM25 (bm25_score)**

1. Wild Hunt — `witcher-3784-0005` (29.3167)
2. Skellige — `witcher-3574-0011` (29.1861)
3. Contract: Skellige's Most Wanted — `witcher-40566-0000` (25.6933)
4. Wild Hunt — `witcher-3784-0000` (25.2467)
5. Wild Hunt — `witcher-3784-0004` (25.0606)
6. Wild Hunt — `witcher-3784-0006` (24.3160)
7. Temple of Freyja — `witcher-8783-0000` (23.0821)
8. Blood on the Battlefield — `witcher-24671-0000` (22.7396)
9. Vildkaarl — `witcher-99581-0000` (22.7020)
10. Mask of Uroboros — `witcher-39939-0000` (22.4873)

### Who did the Bloody Baron ask Geralt to find in exchange for information about Ciri?

Reference: `witcher-20892-0000`

**Dense (similarity)**

1. Geralt of Rivia — `witcher-1801-0059` (0.6247)
2. Family Matters — `witcher-20892-0000` (0.6189)
3. Geralt of Rivia — `witcher-1801-0095` (0.6186)
4. Geralt of Rivia — `witcher-1801-0090` (0.6110)
5. Geralt of Rivia — `witcher-1801-0092` (0.6104)
6. Geralt of Rivia — `witcher-1801-0042` (0.6082)
7. Family Matters — `witcher-20892-0017` (0.6072)
8. Geralt of Rivia — `witcher-1801-0055` (0.6041)
9. Ciri's Story: The King of the Wolves — `witcher-20891-0005` (0.5987)
10. Freixenet — `witcher-9341-0002` (0.5982)

**BM25 (bm25_score)**

1. Family Matters — `witcher-20892-0000` (37.4015)
2. Bloody Baron (quest) — `witcher-20890-0001` (34.9948)
3. Bloody Baron (quest) — `witcher-20890-0003` (33.4690)
4. Geralt of Rivia — `witcher-1801-0092` (31.3165)
5. Geralt of Rivia — `witcher-1801-0091` (29.7582)
6. The Nilfgaardian Connection — `witcher-20889-0002` (29.7458)
7. Family Matters — `witcher-20892-0017` (29.4997)
8. Bloody Baron (quest) — `witcher-20890-0004` (28.4852)
9. Geralt of Rivia — `witcher-1801-0093` (28.2718)
10. Ciri's Story: The King of the Wolves — `witcher-20891-0005` (27.7078)

### Where was the School of the Wolf headquartered?

Reference: `witcher-9242-0000`

**Dense (similarity)**

1. School of the Wolf — `witcher-9242-0000` (0.6217)
2. School of the Bear — `witcher-21071-0007` (0.5714)
3. School of the Wolf — `witcher-9242-0002` (0.5488)
4. Wolf (creature) — `witcher-2154-0001` (0.5144)
5. School of the Wolf — `witcher-9242-0001` (0.5096)
6. School of the Wolf — `witcher-9242-0003` (0.5087)
7. Wolf (creature) — `witcher-2154-0002` (0.5042)
8. Wolf (creature) — `witcher-2154-0000` (0.4995)
9. In Wolf's Clothing — `witcher-24801-0001` (0.4931)
10. School of the Cat — `witcher-8143-0004` (0.4839)

**BM25 (bm25_score)**

1. School of the Wolf — `witcher-9242-0000` (32.1047)
2. School of the Viper — `witcher-14136-0000` (28.5938)
3. School of the Manticore — `witcher-43710-0000` (27.9072)
4. School of the Griffin — `witcher-11741-0000` (26.6238)
5. School of the Bear — `witcher-21071-0000` (25.9431)
6. Kaer Morhen — `witcher-1891-0001` (25.4583)
7. School of the Bear — `witcher-21071-0006` (24.5923)
8. Vesemir — `witcher-2424-0020` (24.3275)
9. School of the Griffin — `witcher-11741-0001` (23.7838)
10. School of the Cat — `witcher-8143-0012` (23.7239)

### What kind of sword is Aerondight?

Reference: `witcher-3565-0000`

**Dense (similarity)**

1. Aerondight — `witcher-3565-0000` (0.6114)
2. Aerondight — `witcher-3565-0001` (0.5694)
3. Zireael (sword) — `witcher-55005-0000` (0.5392)
4. Sword of the Dun Banner — `witcher-12673-0000` (0.5385)
5. Zireael (sword) — `witcher-55005-0001` (0.5331)
6. Viroleda — `witcher-10144-0000` (0.5194)
7. Zireael (sword) — `witcher-55005-0003` (0.5126)
8. There Can Be Only One — `witcher-45652-0001` (0.5043)
9. Cabaret — `witcher-24731-0005` (0.4796)
10. Toussaint Ducal Guard — `witcher-48049-0001` (0.4696)

**BM25 (bm25_score)**

1. Aerondight — `witcher-3565-0001` (21.1910)
2. Aerondight — `witcher-3565-0000` (20.7920)
3. Ripples — `witcher-2761-0006` (15.7290)
4. Iris (sword) — `witcher-48775-0000` (15.1462)
5. There Can Be Only One — `witcher-45652-0001` (15.0535)
6. The Lord of Undvik — `witcher-24803-0020` (14.8124)
7. Friendly vodyan priest — `witcher-4647-0001` (14.7074)
8. There Can Be Only One — `witcher-45652-0009` (14.4543)
9. Free Elves — `witcher-2579-0000` (14.3099)
10. Ripples — `witcher-2761-0008` (14.0408)

### Where was the magical academy of Aretuza situated?

Reference: `witcher-8795-0000`

**Dense (similarity)**

1. Aretuza — `witcher-8795-0000` (0.6026)
2. Aretuza — `witcher-8795-0001` (0.5093)
3. Ban Ard Academy — `witcher-38127-0002` (0.5004)
4. Gallery of Glory — `witcher-118752-0000` (0.4914)
5. Tissaia de Vries — `witcher-4482-0000` (0.4869)
6. Ban Ard Academy — `witcher-38127-0004` (0.4868)
7. Aretuza — `witcher-8795-0002` (0.4845)
8. Thanedd Island — `witcher-8692-0000` (0.4658)
9. Ban Ard Academy — `witcher-38127-0000` (0.4417)
10. Loxia — `witcher-8793-0001` (0.4410)

**BM25 (bm25_score)**

1. Ban Ard Academy — `witcher-38127-0002` (27.1740)
2. Tissaia de Vries — `witcher-4482-0000` (27.1117)
3. Aretuza — `witcher-8795-0000` (26.9090)
4. Gallery of Glory — `witcher-118752-0000` (23.5916)
5. Ban Ard Academy — `witcher-38127-0006` (23.0687)
6. Ban Ard Academy — `witcher-38127-0000` (22.9287)
7. Ban Ard Academy — `witcher-38127-0001` (22.7382)
8. Velen — `witcher-22372-0000` (22.2931)
9. Tissaia de Vries — `witcher-4482-0003` (21.8827)
10. Thanedd Island — `witcher-8692-0000` (20.8983)
