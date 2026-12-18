# Witcher Codex

An educational Retrieval-Augmented Generation (RAG) project for readers of
Andrzej Sapkowski’s books and players of CD Projekt RED’s Witcher games.

The goal is to answer questions such as “How do the Wolf and Cat Schools differ?”,
cite supporting articles and flag insufficient evidence.

The current CLI retrieves the five closest passages for an English query.
Each result includes a chunk ID, title, category, cosine similarity, excerpt
and source URL. Answer generation and citation validation are planned.

## Dataset

The repository includes [1,500 English articles](data/processed/documents.jsonl)
from [Witcher Wiki](https://witcher.fandom.com/) and
[6,304 overlapping chunks](data/processed/chunks.jsonl). Each chunk retains
the article URL, revision ID and offsets in the cleaned document.

The [Lab 2 data card](reports/lab-2/data-card.md) describes the original
6,306 chunks. Lab 3 corrected nested section filtering and repeated article
selection. All 25 reference passages retained their IDs and text.

See [license and attribution](DATA_LICENSE.md) for CC BY-SA 3.0 terms and exceptions.

## Setup

Run these commands from the repository root in Windows PowerShell with Python 3.11.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest -q
```

The encoder uses CUDA when available and otherwise runs on the CPU.
The first run downloads the model from Hugging Face if needed.

## Search the included corpus

Build the title-aware index once. The encoder prepends the article title to
each passage for embedding and keeps the original passage for display.

```powershell
python -m scripts.encode_chunks --with-title
python -m scripts.build_index --with-title
```

If the index already exists, start here.

```powershell
python -m scripts.build_index --with-title --verify-only
python -m scripts.search "Where was the magical academy of Aretuza located?" --with-title
```

Use `--full` to read complete passages or `--top-k 10` to return ten results.
Omitting `--with-title` selects the separate text-only index.

## Compare retrieval methods

With the title-aware index in place, build the text-only baseline once.

```powershell
python -m scripts.encode_chunks
python -m scripts.build_index
```

Then validate the [25 labeled queries](tests/eval-set.jsonl), compare both
persistent indexes with exact search and benchmark five HNSW search budgets.

```powershell
python -m scripts.check_eval_set
python -m scripts.evaluate_persistent
python -m scripts.benchmark_hnsw
```

Both Chroma collections use cosine distance and 384-dimensional embeddings
from `sentence-transformers/all-MiniLM-L6-v2`.

| Persistent HNSW index | Recall@1 | Recall@5 | Recall@10 | MRR@10 |
|---|---:|---:|---:|---:|
| Text | 32% | 68% | 84% | 0.4803 |
| Title + text | 24% | 80% | 88% | 0.4860 |

Adding titles brought the reference into the top five for 20 of 25 queries,
up from 17. First-place hits fell from eight to six. We use titles for
five-passage retrieval. These results describe the same set used to select
the configuration.

The benchmark builds temporary collections and rewrites the
[experiment table](reports/lab-3/hnsw-results.md). It leaves persistent
indexes unchanged. See the [Lab 3 report](reports/lab-3/report.md) for
timing methodology, model choice and limitations.

## Rebuild the corpus

To regenerate the files, place the [MediaWiki archive](https://s3.amazonaws.com/wikia_xml_dumps/w/wi/witcher_pages_current.xml.7z)
in `data/raw/`. Check its MD5 against the data card to reproduce the same dataset.
The pipeline reuses an existing XML file in that directory.

```powershell
python -m src.ingestion.pipeline
```

The first run downloads the `sentence-transformers/all-MiniLM-L6-v2` tokenizer
if needed. The pipeline uses 220-token windows with 33 tokens of overlap.
After changing the corpus, move the old caches and indexes out of `data/index/`
and rebuild both variants. These local files are excluded from Git.

Optional analysis with `python -m src.ingestion.analyze` overwrites the three charts in [reports/lab-2/figures](reports/lab-2/figures/).

See [settings](config/settings.json) and [article selection rules](config/selection.json).

## Architecture

The next stage will combine ChromaDB vector search with BM25 using reciprocal
rank fusion. Local generation will use Qwen 2.5 3B via Ollama.
To prepare the model for that stage, install Ollama and run `ollama pull qwen2.5:3b`.

![Witcher Codex architecture](reports/lab-1/architecture.png)

## Team

- Lab 1 — Новомлинський Віктор
- Labs 2 and 3 — Новомлинський Віктор, Алексієнко Євгеній

ІПЗм-26-1 · Kharkiv National University of Radio Electronics
