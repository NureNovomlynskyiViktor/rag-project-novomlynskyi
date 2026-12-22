# Witcher Codex - RAG evaluation

36 queries | 6304 chunks | Dense@20 + BM25@20 | RRF k=60 | qwen2.5:3b

```text
Recall@5 (macro)               83.87%  (n=31)
  Recall@5 standard            88.00%  (n=25)
  Recall@5 complex             66.67%  (n=6)
All references in top 5        80.65%  (25/31)
Valid citations / accepted    100.00%  (19/19)
Correct negative refusals     100.00%  (5/5)
  Explicit abstentions         80.00%  (4/5)
  Validator fallbacks          20.00%  (1/5)
Accepted / all                 52.78%  (19/36)
Positive non-answers           38.71%  (12/31)
Retried queries                41.67%  (15/36)
Mean query time: 0.963 s
```

Recall@5 averages the fraction of labeled chunks retrieved per positive query. Negatives are excluded. Citation validity checks the label, chunk ID and quotation among accepted responses. A safe negative refusal requires the exact fallback without a citation. Explicit abstentions and validator rejections are shown separately.

These metrics do not establish factual correctness or completeness. Review answers against the gold set. Timing includes retrieval, generation, validation and retries, excluding engine initialization. The first request may include model loading.

| ID | Type | Recall@5 | Status | Citation | Attempts | Answer |
|---|---|---:|---|---|---:|---|
| q001 | standard | 100% | accepted | valid | 1 | Accordingly, Geralt was subjected to further experimental mutagens which rendered his hair white and may have given him greater speed, strength, and stamina than his fellow witchers. [2] |
| q002 | standard | 100% | rejected | - | 2 | Insufficient information. |
| q003 | standard | 100% | accepted | valid | 1 | Janka [1] |
| q004 | standard | 100% | accepted | valid | 1 | because she was erroneously thought to have been killed during the Battle of Sodden Hill, she passed into history as Merigold the Fearless. [1] |
| q005 | standard | 100% | rejected | - | 2 | Insufficient information. |
| q006 | standard | 100% | accepted | valid | 2 | The Witchers Trail [4] |
| q007 | standard | 100% | accepted | valid | 1 | Novigrad is a free city within Redania and is therefore not subject to the rule of that kingdom. [2] |
| q008 | standard | 100% | accepted | valid | 1 | Oxenfurt is a Redanian city located on the northern shore of the Pontar river and southeast of Novigrad. [1] |
| q009 | standard | 0% | accepted | valid | 1 | Klara Larissa de Winter [2] |
| q010 | standard | 0% | accepted | valid | 1 | Geralt's first stop is the bedrooms as they went missing in the middle of the night. [4] |
| q011 | standard | 100% | accepted | valid | 1 | a raven feather, the spirit's bones, and lastly, a wild, black horse. [3] |
| q012 | standard | 100% | rejected | - | 2 | Insufficient information. |
| q013 | standard | 100% | rejected | - | 2 | Insufficient information. |
| q014 | standard | 100% | accepted | valid | 1 | Bruxa is a very powerful type of vampire that takes on the appearance of a dark-haired, young human, most often female, but whose natural form is that of a large, black bat with sharp fangs and claws. [1] |
| q015 | standard | 100% | accepted | valid | 1 | Drowners [1] |
| q016 | standard | 100% | rejected | - | 2 | Insufficient information. |
| q017 | standard | 100% | rejected | - | 2 | Insufficient information. |
| q018 | standard | 100% | rejected | - | 2 | Insufficient information. |
| q019 | standard | 100% | accepted | valid | 1 | Hen Ichaer [1] |
| q020 | standard | 100% | accepted | valid | 1 | The nature of the boon is unknown to one or both parties. [1] |
| q021 | standard | 0% | accepted | valid | 1 | trade and agriculture [2] |
| q022 | standard | 100% | accepted | valid | 1 | the jarls of the seven major clans [1] |
| q023 | standard | 100% | accepted | valid | 1 | 1,500 years [3] |
| q024 | standard | 100% | accepted | valid | 2 | The Northern victory at Brenna paved the way to the eventual Peace of Cintra to be signed the following month. [1] |
| q025 | standard | 100% | accepted | valid | 1 | Aerondight is a silver sword used in fighting monsters, and is relatively ineffective against humans. [1] |
| q026 | complex | 50% | accepted | valid | 1 | The Witchers Trail [2] |
| q027 | complex | 100% | rejected | - | 2 | Insufficient information. |
| q028 | complex | 100% | rejected | - | 2 | Insufficient information. |
| q029 | complex | 50% | rejected | - | 2 | Insufficient information. |
| q030 | complex | 0% | rejected | - | 2 | Insufficient information. |
| q031 | complex | 100% | rejected | - | 2 | Insufficient information. |
| q032 | negative | - | insufficient | - | 1 | Insufficient information. |
| q033 | negative | - | insufficient | - | 1 | Insufficient information. |
| q034 | negative | - | insufficient | - | 1 | Insufficient information. |
| q035 | negative | - | rejected | - | 2 | Insufficient information. |
| q036 | negative | - | insufficient | - | 1 | Insufficient information. |
