# Witcher Codex - RAG evaluation

36 queries | Dense@20 + BM25@20 | RRF k=60 | Top-10 passages | qwen2.5:3b

```text
Recall@5 (macro)               83.87%  (n=31)
  Recall@5 standard            88.00%  (n=25)
  Recall@5 complex             66.67%  (n=6)
All references in top 5        80.65%  (25/31)
Valid citations / accepted    100.00%  (26/26)
Correct negative refusals     100.00%  (5/5)
  Explicit abstentions         80.00%  (4/5)
  Validator fallbacks          20.00%  (1/5)
Accepted / all                 72.22%  (26/36)
Positive non-answers           16.13%  (5/31)
Retried queries                19.44%  (7/36)
Mean query time: 0.590 s
```

Recall@5 averages the fraction of labeled chunks retrieved per positive query. Negatives are excluded. Citation validity checks the label, chunk ID and quotation among accepted responses. A safe negative refusal requires the exact fallback without a citation. Explicit abstentions and validator rejections are shown separately.

These metrics do not establish factual correctness or completeness. Review answers against the gold set. Timing includes retrieval, generation, validation and retries, excluding engine initialization. The first request may include model loading.

| ID | Type | Recall@5 | Status | Citation | Attempts | Answer |
|---|---|---:|---|---|---:|---|
| q001 | standard | 100% | accepted | valid | 1 | His hair turning white [2] |
| q002 | standard | 100% | accepted | valid | 1 | Duny [4] |
| q003 | standard | 100% | accepted | valid | 1 | Janka [1] |
| q004 | standard | 100% | accepted | valid | 1 | Because she was erroneously thought to have been killed during the Battle of Sodden Hill [1] |
| q005 | standard | 100% | rejected | - | 2 | Insufficient information. |
| q006 | standard | 100% | accepted | valid | 1 | Kaedwen Trail [2] |
| q007 | standard | 100% | accepted | valid | 1 | Novigrad is a free city within Redania and is therefore not subject to the rule of that kingdom. [2] |
| q008 | standard | 100% | accepted | valid | 1 | northern shore [1] |
| q009 | standard | 0% | insufficient | - | 2 | Insufficient information. |
| q010 | standard | 0% | accepted | valid | 2 | Geralt must investigate the northern part of Oxenfurt, near the docks, to find Tamara. [3] |
| q011 | standard | 100% | accepted | valid | 1 | a raven feather, the spirit's bones, and lastly, a wild, black horse [3] |
| q012 | standard | 100% | accepted | valid | 2 | Defending Kaer Morhen is the very first quest of the game and it spans the entirety of the Prologue. [1] |
| q013 | standard | 100% | accepted | valid | 1 | The herbalist Tomira in White Orchard gives Geralt the quest On Death's Bed. [2] |
| q014 | standard | 100% | accepted | valid | 1 | A bruxa's natural form is that of a large, black bat with sharp fangs and claws. [1] |
| q015 | standard | 100% | accepted | valid | 1 | Drowners, also known as muire d'yaeblen in Skellige or vodniks [1] |
| q016 | standard | 100% | insufficient | - | 1 | Insufficient information. |
| q017 | standard | 100% | accepted | valid | 1 | The Dyn Marv Caravan [2] |
| q018 | standard | 100% | accepted | valid | 1 | Mages and priests [4] |
| q019 | standard | 100% | accepted | valid | 1 | Elder Blood [1] |
| q020 | standard | 100% | accepted | valid | 1 | The boon whose nature is unknown to one or both parties. [1] |
| q021 | standard | 0% | accepted | valid | 1 | trade and agriculture [2] |
| q022 | standard | 100% | accepted | valid | 1 | The King of the Skellige Isles is elected by the jarls of the seven major clans during traditional moots. [1] |
| q023 | standard | 100% | accepted | valid | 1 | 1,500 years [1] |
| q024 | standard | 100% | accepted | valid | 1 | The Peace of Cintra [1] |
| q025 | standard | 100% | accepted | valid | 1 | Aerondight is a silver sword used in fighting monsters, and is relatively ineffective against humans. [1] |
| q026 | complex | 50% | rejected | - | 2 | Insufficient information. |
| q027 | complex | 100% | rejected | - | 2 | Insufficient information. |
| q028 | complex | 100% | accepted | valid | 1 | Redania profits from trade and agriculture [4] |
| q029 | complex | 50% | accepted | valid | 1 | Triss was known as the Fourteenth of the Hill because she was erroneously thought to have been killed during the Battle of Sodden Hill. [1] |
| q030 | complex | 0% | accepted | valid | 1 | Geralt must avoid having the silver blade Tor'haerne in his possession before completing the quest for Berengar's Blade. [1] |
| q031 | complex | 100% | accepted | valid | 1 | Vesemir defended the village of Toussaint from vampires in two encounters. [2] |
| q032 | negative | - | rejected | - | 2 | Insufficient information. |
| q033 | negative | - | insufficient | - | 1 | Insufficient information. |
| q034 | negative | - | insufficient | - | 1 | Insufficient information. |
| q035 | negative | - | insufficient | - | 1 | Insufficient information. |
| q036 | negative | - | insufficient | - | 1 | Insufficient information. |
