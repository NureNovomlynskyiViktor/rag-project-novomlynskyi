# Data License and Attribution

## Data Source

Witcher Codex uses encyclopedic content from Witcher Wiki
as its knowledge base.

| Parameter | Value |
|---|---|
| Source | Witcher Wiki (Fandom) |
| Website | https://witcher.fandom.com/ |
| Language | English |
| Dataset format | MediaWiki XML dump |
| Archive | witcher_pages_current.xml.7z |
| Dump date | 2026-01-22 |
| Acquisition date | 2026-12-17 |
| Target corpus size | 1,500 documents |
| License | CC BY-SA 3.0 Unported, unless otherwise noted |

## Dataset Download

The original XML dump is available at:

https://s3.amazonaws.com/wikia_xml_dumps/w/wi/witcher_pages_current.xml.7z

## License

Eligible textual content from Witcher Wiki is licensed under
the Creative Commons Attribution-ShareAlike 3.0 Unported
license (CC BY-SA 3.0), unless otherwise specified.

License details:

https://creativecommons.org/licenses/by-sa/3.0/

Fandom licensing policy:

https://www.fandom.com/licensing

## Attribution

Original encyclopedic content is attributed to the
contributors of Witcher Wiki.

Each processed document and chunk will retain its original
article title, source URL and revision identifier where
available. Article links provide access to the original
content and its contribution history.

## Data Processing

The planned preprocessing pipeline includes:

- Article selection and filtering.
- Removal of MediaWiki and HTML markup.
- Text cleaning and normalization.
- Metadata extraction.
- Text chunking with overlap.
- Conversion to JSONL format.

Redistributed adaptations of eligible source content
will retain the CC BY-SA 3.0 license and attribution.

## Content Exclusions

The dataset is intended to exclude:

- Images, screenshots and multimedia files.
- Verbatim excerpts from copyrighted literary works.
- Original game dialogues and other proprietary game text.
- Third-party content not licensed for redistribution.
- Content unrelated to the selected subject domain.

## Project Scope

The corpus covers the literary universe created by
Andrzej Sapkowski and the video game universe developed
by CD Projekt RED.

## Disclaimer

Witcher Codex is an independent educational project.
It is not affiliated with or endorsed by Andrzej Sapkowski,
CD Projekt RED, Fandom or Witcher Wiki.

Rights to the original literary works, video games
and associated trademarks remain with their respective
rights holders.

This document applies to the source and processed
textual corpus, not to the project's source code.