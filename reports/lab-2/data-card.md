# Witcher Codex — Data Card

## Source and scope

Witcher Codex uses English articles from [Witcher Wiki](https://witcher.fandom.com/) for retrieval and question answering about Andrzej Sapkowski’s books and CD Projekt RED’s games. The corpus includes story quests and selected artifacts.

- [MediaWiki XML dump](https://s3.amazonaws.com/wikia_xml_dumps/w/wi/witcher_pages_current.xml.7z), archive last modified 22 January 2026, downloaded 17 December 2026.
- Archive MD5 `7d158e1ac5de63306a58e2e819d62bc8`.
- Attribution to Witcher Wiki contributors. Eligible text and its adaptations are shared under [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) unless otherwise noted. See [data licensing and exclusions](../../DATA_LICENSE.md). Each record retains the article title, source URL, page ID and revision ID.

## Selection and cleaning

The dump contained 104,324 pages. Removing redirects and pages outside the main namespace left 12,250 articles. After cleaning, length filtering (minimum 100 characters) and classification, 4,646 candidates remained. No duplicate texts were found after normalizing case and whitespace. [Selection rules](../../config/selection.json) use nine category quotas, 34 priority titles and seed 42.

The pipeline strips markup, filters out sections such as galleries and quest journals, and normalizes Unicode and whitespace. The counts below compare the same 1,500 article revisions before and after cleaning.

| Metric | Value |
|---|---:|
| Raw / cleaned characters | 8,366,270 / 4,756,694 |
| Character reduction | 43.14% |
| Words / distinct word forms | 812,903 / 26,314 |
| Documents / chunks | 1,500 / 6,306 |
| Tokens before / after overlap | 1,087,026 / 1,245,624 |
| Mean / median tokens per chunk | 197.53 / 220 |
| Minimum / maximum tokens per chunk | 34 / 220 |

## Chunking

The `sentence-transformers/all-MiniLM-L6-v2` tokenizer produces windows of 220 tokens with a 33-token overlap (15%) and a stride of 187. Windows stay within one document. Counts exclude special tokens. Each chunk stores its source document ID, zero-based index, stable chunk ID and character and token offsets with exclusive end positions.

## Top 20 words

Counts use cleaned documents before chunking, so overlapping text is counted once. Words are case-folded, internal apostrophes are retained and stop words are included.

| Rank | Word | Count | Rank | Word | Count |
|---:|---|---:|---:|---|---:|
| 1 | the | 62,177 | 11 | as | 6,592 |
| 2 | to | 27,603 | 12 | you | 6,465 |
| 3 | and | 24,255 | 13 | his | 5,986 |
| 4 | of | 22,545 | 14 | that | 5,779 |
| 5 | a | 17,747 | 15 | geralt | 5,769 |
| 6 | in | 14,480 | 16 | for | 5,764 |
| 7 | was | 7,314 | 17 | her | 5,260 |
| 8 | is | 7,273 | 18 | by | 5,092 |
| 9 | with | 7,150 | 19 | it | 4,957 |
| 10 | he | 7,064 | 20 | on | 4,940 |

[Categories](figures/category_distribution.png) · [Partial chunk sizes](figures/chunk_size_distribution.png) · [Top words without stop words](figures/top_words.png)

## Limitations

- Fan-written articles may contain inaccuracies, spoilers or conflicting accounts of branching quests. Category quotas affect term frequencies and coverage.
- Removing templates and tables can lose context. Filters may miss quotations or references to other adaptations. Manual review covered two samples of ten articles across successive versions.
- WordPiece boundaries can split words. Short final chunks may provide little context.

## Reproduction

Place the specified archive in `data/raw/`. From the repository root, run `python -m src.ingestion.pipeline` to create UTF-8 files `documents.jsonl` and `chunks.jsonl` in `data/processed/`. Run `python -m src.ingestion.analyze` to reproduce the statistics and figures.
