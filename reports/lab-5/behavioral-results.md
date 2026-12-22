# Behavioral tests

Hybrid RRF | Top-5 | qwen2.5:3b | 6 tests | 10 requests

Passed: 2/6

MFT checks a single fact. INV requires the expected fact for both phrasings. DIR requires the new fact after changing the subject and excludes the competing answer. Every step requires an accepted answer and a valid citation. Matching ignores case, accents and extra whitespace. These are fact-presence checks. Inspect the full answers for negation, ambiguity or unsupported additions.

## MFT1 - FAIL

- Question: What is the nickname of the trail leading to Kaer Morhen?
- Expected: The Killer
- Answer: The Witchers Trail [4]
- Source: witcher-1891-0000
- Evidence: The castle can only be reached by "The Witchers Trail", nicknamed "The Killer", which is easy to miss and encircles the keep.
- Attempts: 2
- Result: expected fact missing

## MFT2 - FAIL

- Question: Which witcher school did Geralt of Rivia belong to?
- Expected: School of the Wolf / Wolf School
- Answer: Insufficient information.
- Source: -
- Evidence: -
- Attempts: 2
- Result: rejected

## INV1 - PASS

- Question: Where was the magical academy of Aretuza located?
- Expected: Thanedd
- Answer: Aretuza was a magical academy for young ladies situated next to Garstang palace on Thanedd Island [2]
- Source: witcher-8795-0000
- Evidence: Aretuza was a magical academy for young ladies situated next to Garstang palace on Thanedd Island, that was founded by Klara Larissa de Winter in 839.
- Attempts: 2
- Result: pass

- Question: Where was the magical academy of Aretuza situated?
- Expected: Thanedd
- Answer: Aretuza was a magical academy for young ladies situated next to Garstang palace on Thanedd Island, that was founded by Klara Larissa de Winter in 839. [2]
- Source: witcher-8795-0000
- Evidence: Aretuza was a magical academy for young ladies situated next to Garstang palace on Thanedd Island, that was founded by Klara Larissa de Winter in 839.
- Attempts: 2
- Result: pass

## INV2 - FAIL

- Question: What do the people of Skellige call the Wild Hunt?
- Expected: Wraiths of Mörhogg
- Answer: The Wild Hunt, or Wraiths of Mörhogg as they are called in Skellige [3]
- Source: witcher-3784-0000
- Evidence: The Wild Hunt, or Wraiths of Mörhogg as they are called in Skellige, was widely believed to be a group of specters galloping in the sky.
- Attempts: 1
- Result: pass

- Question: By what other name is the Wild Hunt known in Skellige?
- Expected: Wraiths of Mörhogg
- Answer: Insufficient information.
- Source: -
- Evidence: -
- Attempts: 2
- Result: rejected

## DIR1 - PASS

- Question: What is the capital of Redania?
- Expected: Tretogor
- Answer: Tretogor [3]
- Source: witcher-4895-0000
- Evidence: Tretogor (Common Slavic: Three Mountains) is the capital of Redania since King Vestibor and the location of the royal court.
- Attempts: 2
- Result: pass

- Question: What is the capital of Temeria?
- Expected: Vizima / Wyzim / Wyzima
- Answer: Vizima [3]
- Source: witcher-1835-0000
- Evidence: Vizima, Wyzim, or Wyzima (Polish: Wyzima) is the capital city of Temeria, one of the Northern Kingdoms.
- Attempts: 1
- Result: pass

## DIR2 - FAIL

- Question: Which witcher school did Geralt of Rivia belong to?
- Expected: School of the Wolf / Wolf School
- Answer: Insufficient information.
- Source: -
- Evidence: -
- Attempts: 2
- Result: rejected

- Question: Which witcher school did Gerring of Kharkiv belong to?
- Expected: School of the Viper / Viper School
- Answer: Gerring of Kharkiv belonged to the School of the Viper. [1]
- Source: witcher-95904-0000
- Evidence: Gerring of Kharkiv was a witcher from the School of the Viper, notable for killing the werewolf-like creature Maugrim and its creator, the rogue mage Eira Frostsinger.
- Attempts: 1
- Result: pass
