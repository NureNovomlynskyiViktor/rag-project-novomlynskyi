# End-to-end RAG examples

6304 chunks | Dense@20 + BM25@20 | RRF k=60 | Top-5 | qwen2.5:3b

Ranks refer to the cited chunk. A dash means no citation or no rank within that retriever's candidate budget. Status is the pipeline decision, not an independent correctness score.

| Topic | Dense | BM25 | RRF rank | Status | Attempts | Final answer |
|---|---:|---:|---:|---|---:|---|
| Aretuza | 1 | 8 | 2 | accepted | 2 | Aretuza was a magical academy for young ladies situated next to Garstang palace on Thanedd Island [2] |
| Bloody Baron | 2 | 1 | 1 | accepted | 1 | his missing wife (Anna) and daughter (Tamara) [1] |
| Wild Hunt name | 3 | 4 | 3 | accepted | 1 | The Wild Hunt, or Wraiths of Mörhogg as they are called in Skellige [3] |
| Wild Hunt leader | - | 1 | 5 | accepted | 1 | Eredin Bréacc Glas, also dubbed Sparrowhawk by the unicorns, was an Aen Elle elf and commander of an elven cavalry known as the Wild Hunt. [5] |
| Wolf School | 1 | 1 | 1 | accepted | 1 | Kaer Morhen [1] |
| Aerondight | 8 | 5 | 3 | accepted | 1 | Aerondight is a Relic silver sword which deals increased damage with each blow it lands in a fight. [3] |
| Ukraine | - | - | - | insufficient | 1 | Insufficient information. |

## 1. Where was the magical academy of Aretuza located?

**Answer** Aretuza was a magical academy for young ladies situated next to Garstang palace on Thanedd Island [2]

**Evidence [2]** Aretuza was a magical academy for young ladies situated next to Garstang palace on Thanedd Island, that was founded by Klara Larissa de Winter in 839.

Rejected attempt — Support check failed (passage 14, source [2])

| Rank | Title | Chunk ID | Dense | BM25 | RRF score |
|---:|---|---|---:|---:|---:|
| 1 | [Tissaia de Vries](<https://witcher.fandom.com/wiki/Tissaia_de_Vries>) | witcher-4482-0000 | 5 | 3 | 0.031258 |
| 2 | [Aretuza](<https://witcher.fandom.com/wiki/Aretuza>) | witcher-8795-0000 | 1 | 8 | 0.031099 |
| 3 | [Ban Ard Academy](<https://witcher.fandom.com/wiki/Ban_Ard_Academy>) | witcher-38127-0002 | 3 | 6 | 0.031025 |
| 4 | [Gallery of Glory](<https://witcher.fandom.com/wiki/Gallery_of_Glory>) | witcher-118752-0000 | 4 | 5 | 0.031010 |
| 5 | [Ban Ard Academy](<https://witcher.fandom.com/wiki/Ban_Ard_Academy>) | witcher-38127-0000 | 9 | 2 | 0.030622 |

## 2. Who did the Bloody Baron ask Geralt to find in exchange for information about Ciri?

**Answer** his missing wife (Anna) and daughter (Tamara) [1]

**Evidence [1]** In this quest, Geralt is asked by Baron Phillip Strenger to help him find his missing wife (Anna) and daughter (Tamara) in exchange for information regarding Ciri's whereabouts.

| Rank | Title | Chunk ID | Dense | BM25 | RRF score |
|---:|---|---|---:|---:|---:|
| 1 | [Family Matters](<https://witcher.fandom.com/wiki/Family_Matters>) | witcher-20892-0000 | 2 | 1 | 0.032522 |
| 2 | [Geralt of Rivia](<https://witcher.fandom.com/wiki/Geralt_of_Rivia>) | witcher-1801-0092 | 5 | 4 | 0.031010 |
| 3 | [Family Matters](<https://witcher.fandom.com/wiki/Family_Matters>) | witcher-20892-0017 | 7 | 7 | 0.029851 |
| 4 | [Bloody Baron (quest)](<https://witcher.fandom.com/wiki/Bloody_Baron_(quest)>) | witcher-20890-0003 | 13 | 3 | 0.029572 |
| 5 | [Geralt of Rivia](<https://witcher.fandom.com/wiki/Geralt_of_Rivia>) | witcher-1801-0091 | 11 | 5 | 0.029469 |

## 3. What do the people of Skellige call the Wild Hunt?

**Answer** The Wild Hunt, or Wraiths of Mörhogg as they are called in Skellige [3]

**Evidence [3]** The Wild Hunt, or Wraiths of Mörhogg as they are called in Skellige, was widely believed to be a group of specters galloping in the sky.

| Rank | Title | Chunk ID | Dense | BM25 | RRF score |
|---:|---|---|---:|---:|---:|
| 1 | [Wild Hunt](<https://witcher.fandom.com/wiki/Wild_Hunt>) | witcher-3784-0005 | 1 | 1 | 0.032787 |
| 2 | [Wild Hunt](<https://witcher.fandom.com/wiki/Wild_Hunt>) | witcher-3784-0004 | 2 | 5 | 0.031514 |
| 3 | [Wild Hunt](<https://witcher.fandom.com/wiki/Wild_Hunt>) | witcher-3784-0000 | 3 | 4 | 0.031498 |
| 4 | [Skellige](<https://witcher.fandom.com/wiki/Skellige>) | witcher-3574-0011 | 12 | 2 | 0.030018 |
| 5 | [Wild Hunt](<https://witcher.fandom.com/wiki/Wild_Hunt>) | witcher-3784-0006 | 9 | 6 | 0.029644 |

## 4. Who was the leader of the Wild Hunt?

**Answer** Eredin Bréacc Glas, also dubbed Sparrowhawk by the unicorns, was an Aen Elle elf and commander of an elven cavalry known as the Wild Hunt. [5]

**Evidence [5]** Eredin Bréacc Glas, also dubbed Sparrowhawk by the unicorns, was an Aen Elle elf and commander of an elven cavalry known as the Wild Hunt.

| Rank | Title | Chunk ID | Dense | BM25 | RRF score |
|---:|---|---|---:|---:|---:|
| 1 | [Hunting the Wild Hunt](<https://witcher.fandom.com/wiki/Hunting_the_Wild_Hunt>) | witcher-2774-0000 | 12 | 8 | 0.028595 |
| 2 | [Wild Hunt](<https://witcher.fandom.com/wiki/Wild_Hunt>) | witcher-3784-0028 | 8 | 12 | 0.028595 |
| 3 | [Wild Hunt](<https://witcher.fandom.com/wiki/Wild_Hunt>) | witcher-3784-0005 | 16 | 17 | 0.026145 |
| 4 | [Wild Hunt](<https://witcher.fandom.com/wiki/Wild_Hunt>) | witcher-3784-0004 | 1 | - | 0.016393 |
| 5 | [Eredin Bréacc Glas](<https://witcher.fandom.com/wiki/Eredin_Br%C3%A9acc_Glas>) | witcher-9796-0000 | - | 1 | 0.016393 |

## 5. Where was the School of the Wolf headquartered?

**Answer** Kaer Morhen [1]

**Evidence [1]** School of the Wolf was a school of witchers headquartered at Kaer Morhen in Kaedwen.

| Rank | Title | Chunk ID | Dense | BM25 | RRF score |
|---:|---|---|---:|---:|---:|
| 1 | [School of the Wolf](<https://witcher.fandom.com/wiki/School_of_the_Wolf>) | witcher-9242-0000 | 1 | 1 | 0.032787 |
| 2 | [School of the Wolf](<https://witcher.fandom.com/wiki/School_of_the_Wolf>) | witcher-9242-0002 | 3 | 11 | 0.029958 |
| 3 | [School of the Bear](<https://witcher.fandom.com/wiki/School_of_the_Bear>) | witcher-21071-0007 | 2 | 14 | 0.029643 |
| 4 | [School of the Viper](<https://witcher.fandom.com/wiki/School_of_the_Viper>) | witcher-14136-0000 | 16 | 2 | 0.029287 |
| 5 | [Kaer Morhen](<https://witcher.fandom.com/wiki/Kaer_Morhen>) | witcher-1891-0001 | 11 | 6 | 0.029236 |

## 6. What kind of sword is Aerondight?

**Answer** Aerondight is a Relic silver sword which deals increased damage with each blow it lands in a fight. [3]

**Evidence [3]** The sword Geralt receives, called Aerondight, is a Relic silver sword which deals increased damage with each blow it lands in a fight.

| Rank | Title | Chunk ID | Dense | BM25 | RRF score |
|---:|---|---|---:|---:|---:|
| 1 | [Aerondight](<https://witcher.fandom.com/wiki/Aerondight>) | witcher-3565-0000 | 1 | 2 | 0.032522 |
| 2 | [Aerondight](<https://witcher.fandom.com/wiki/Aerondight>) | witcher-3565-0001 | 2 | 1 | 0.032522 |
| 3 | [There Can Be Only One](<https://witcher.fandom.com/wiki/There_Can_Be_Only_One>) | witcher-45652-0001 | 8 | 5 | 0.030090 |
| 4 | [Zireael (sword)](<https://witcher.fandom.com/wiki/Zireael_(sword)>) | witcher-55005-0003 | 7 | 19 | 0.027584 |
| 5 | [Ripples](<https://witcher.fandom.com/wiki/Ripples>) | witcher-2761-0006 | - | 3 | 0.015873 |

## 7. What is the capital of Ukraine?

**Answer** Insufficient information.

| Rank | Title | Chunk ID | Dense | BM25 | RRF score |
|---:|---|---|---:|---:|---:|
| 1 | [Gerring of Kharkiv](<https://witcher.fandom.com/wiki/Gerring_of_Kharkiv>) | witcher-95904-0002 | 1 | 1 | 0.032787 |
| 2 | [Maribor](<https://witcher.fandom.com/wiki/Maribor>) | witcher-30206-0000 | 10 | 4 | 0.029911 |
| 3 | [Brugge (city)](<https://witcher.fandom.com/wiki/Brugge_(city)>) | witcher-7581-0000 | 8 | 9 | 0.029199 |
| 4 | [Tretogor](<https://witcher.fandom.com/wiki/Tretogor>) | witcher-4895-0000 | 15 | 7 | 0.028259 |
| 5 | [Beauclair](<https://witcher.fandom.com/wiki/Beauclair>) | witcher-7528-0000 | 17 | 6 | 0.028139 |
