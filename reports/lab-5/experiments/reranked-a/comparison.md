# Baseline vs reranked A

36 queries | Dense@20 + BM25@20 | RRF k=60 | Top-10 passages | qwen2.5:3b

The same labeled questions are used for both runs. Each column shows the final answer. Acceptance and citation format are not semantic grades. Review each requested fact against the expected answer. Allow synonyms and alternative evidence. The first call may include model loading.

## Baseline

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

## Reranked A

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

Changed top-5 IDs or order: -
Changed Recall@5: -
Newly accepted: q002, q012, q013, q017, q018, q028, q029, q030, q031
No longer accepted: q009, q026
Negative refusal failures: -
Invalid citations: -
```

## Manual review

| ID | Expected | Baseline | Reranked A |
|---|---|---|---|
| q001 | Further experimental mutagens turned his hair white. | Accordingly, Geralt was subjected to further experimental mutagens which rendered his hair white and may have given him greater speed, strength, and stamina than his fellow witchers. [2] | His hair turning white [2] |
| q002 | Duny. | Insufficient information. | Duny [4] |
| q003 | Janka. | Janka [1] | Janka [1] |
| q004 | She was mistakenly believed to have died at the Battle of Sodden Hill. | because she was erroneously thought to have been killed during the Battle of Sodden Hill, she passed into history as Merigold the Fearless. [1] | Because she was erroneously thought to have been killed during the Battle of Sodden Hill [1] |
| q005 | Fox Hollow. | Insufficient information. | Insufficient information. |
| q006 | The Killer. | The Witchers Trail [4] | Kaedwen Trail [2] |
| q007 | Novigrad is a free city within Redania. | Novigrad is a free city within Redania and is therefore not subject to the rule of that kingdom. [2] | Novigrad is a free city within Redania and is therefore not subject to the rule of that kingdom. [2] |
| q008 | The northern bank. | Oxenfurt is a Redanian city located on the northern shore of the Pontar river and southeast of Novigrad. [1] | northern shore [1] |
| q009 | Klara Larissa de Winter. | Klara Larissa de Winter [2] | Insufficient information. |
| q010 | The Baron's chamber. | Geralt's first stop is the bedrooms as they went missing in the middle of the night. [4] | Geralt must investigate the northern part of Oxenfurt, near the docks, to find Tamara. [3] |
| q011 | A raven feather, the spirit's bones and a wild black horse. | a raven feather, the spirit's bones, and lastly, a wild, black horse. [3] | a raven feather, the spirit's bones, and lastly, a wild, black horse [3] |
| q012 | Berengar's Blade. | Insufficient information. | Defending Kaer Morhen is the very first quest of the game and it spans the entirety of the Prologue. [1] |
| q013 | Tomira. | Insufficient information. | The herbalist Tomira in White Orchard gives Geralt the quest On Death's Bed. [2] |
| q014 | A large black bat with sharp fangs and claws. | Bruxa is a very powerful type of vampire that takes on the appearance of a dark-haired, young human, most often female, but whose natural form is that of a large, black bat with sharp fangs and claws. [1] | A bruxa's natural form is that of a large, black bat with sharp fangs and claws. [1] |
| q015 | Drowners. | Drowners [1] | Drowners, also known as muire d'yaeblen in Skellige or vodniks [1] |
| q016 | The millstone of a destroyed windmill. | Insufficient information. | Insufficient information. |
| q017 | The Dyn Marv Caravan. | Insufficient information. | The Dyn Marv Caravan [2] |
| q018 | Mages and priests. | Insufficient information. | Mages and priests [4] |
| q019 | Hen Ichaer. | Hen Ichaer [1] | Elder Blood [1] |
| q020 | The nature of the reward is unknown to one or both parties. | The nature of the boon is unknown to one or both parties. [1] | The boon whose nature is unknown to one or both parties. [1] |
| q021 | Trade and agriculture. | trade and agriculture [2] | trade and agriculture [2] |
| q022 | The jarls of the seven major clans. | the jarls of the seven major clans [1] | The King of the Skellige Isles is elected by the jarls of the seven major clans during traditional moots. [1] |
| q023 | 1,500 years. | 1,500 years [3] | 1,500 years [1] |
| q024 | The Peace of Cintra. | The Northern victory at Brenna paved the way to the eventual Peace of Cintra to be signed the following month. [1] | The Peace of Cintra [1] |
| q025 | It is a silver sword meant for monsters and is relatively ineffective against humans. | Aerondight is a silver sword used in fighting monsters, and is relatively ineffective against humans. [1] | Aerondight is a silver sword used in fighting monsters, and is relatively ineffective against humans. [1] |
| q026 | The trail is called The Killer, and the Cat School uses the Dyn Marv Caravan. | The Witchers Trail [2] | Insufficient information. |
| q027 | Her father used the alias Duny, and Yennefer was born Janka. | Insufficient information. | Insufficient information. |
| q028 | Oxenfurt is on the northern bank. Redania profits from trade and agriculture. | Insufficient information. | Redania profits from trade and agriculture [4] |
| q029 | Janka was Yennefer's birth name. Triss was called the Fourteenth of the Hill because people mistakenly thought she had died at the Battle of Sodden Hill. | Insufficient information. | Triss was known as the Fourteenth of the Hill because she was erroneously thought to have been killed during the Battle of Sodden Hill. [1] |
| q030 | Finish On Death's Bed before finishing Lilac and Gooseberries, and Berengar's Blade before starting the council at Kaer Morhen. | Insufficient information. | Geralt must avoid having the silver blade Tor'haerne in his possession before completing the quest for Berengar's Blade. [1] |
| q031 | Vesemir defended Fox Hollow. Golyat used the millstone of a destroyed windmill. | Insufficient information. | Vesemir defended the village of Toussaint from vampires in two encounters. [2] |
| q032 | Insufficient information. | Insufficient information. | Insufficient information. |
| q033 | Insufficient information. | Insufficient information. | Insufficient information. |
| q034 | Insufficient information. | Insufficient information. | Insufficient information. |
| q035 | Insufficient information. | Insufficient information. | Insufficient information. |
| q036 | Insufficient information. | Insufficient information. | Insufficient information. |
