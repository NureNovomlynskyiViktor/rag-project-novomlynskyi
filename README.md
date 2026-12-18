# Witcher Codex

An educational Retrieval-Augmented Generation (RAG) project for readers of
Andrzej Sapkowski’s books and players of CD Projekt RED’s Witcher games.

The goal is to answer questions such as “How do the Wolf and Cat Schools differ?”,
cite supporting articles and flag insufficient evidence.

**Current status:** Corpus preparation, chunking and analysis are complete.
Retrieval, answer generation and citation validation are planned.

## Dataset

The repository includes 1,500 English articles from [Witcher Wiki](https://witcher.fandom.com/)
and 6,306 overlapping chunks. Each chunk keeps the article URL, revision ID
and position in the source document.

- [Documents](data/processed/documents.jsonl) and [chunks](data/processed/chunks.jsonl)
- [Data card and statistics](reports/lab-2/data-card.md)
- [License and attribution](DATA_LICENSE.md) — CC BY-SA 3.0 unless otherwise noted

## Setup

From the repository root, using Python 3.11 and Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest -q
```

## Rebuild the corpus

To regenerate the files, place the [MediaWiki archive](https://s3.amazonaws.com/wikia_xml_dumps/w/wi/witcher_pages_current.xml.7z)
in `data/raw/`. Check its MD5 against the data card to reproduce the same dataset.
The pipeline reuses an existing XML file in that directory.

```powershell
python -m src.ingestion.pipeline
python -m src.ingestion.analyze
```

The first run downloads the `sentence-transformers/all-MiniLM-L6-v2` tokenizer
if needed. The pipeline uses 220-token windows with 33 tokens of overlap.
Analysis writes three charts to [reports/lab-2/figures](reports/lab-2/figures/).

See [settings](config/settings.json) and [article selection rules](config/selection.json).

## Architecture

The planned CLI combines ChromaDB vector search with BM25 using reciprocal
rank fusion. Local generation will use Qwen 2.5 3B via Ollama.
To prepare the model for that stage, install Ollama and run `ollama pull qwen2.5:3b`.

![Witcher Codex architecture](reports/lab-1/architecture.png)

## Team

- Lab 1 — Новомлинський Віктор
- Lab 2 — Новомлинський Віктор, Алексієнко Євгеній

ІПЗм-26-1 · Kharkiv National University of Radio Electronics
