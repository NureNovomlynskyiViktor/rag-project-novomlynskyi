# Witcher Codex

An intelligent encyclopedia of The Witcher universe using
Retrieval-Augmented Generation (RAG).

## About

Witcher Codex is an educational project designed to provide
source-grounded answers about the literary universe of Andrzej
Sapkowski and the video games developed by CD Projekt RED.

The target users are players, readers and fans interested
in characters, history, locations, creatures and mythology.

Example queries:

- Who is Geralt of Rivia?
- What is the Conjunction of the Spheres?
- What is Kaer Morhen?
- How do the Wolf and Cat Schools differ?

The system is designed to provide answers with source citations
and refuse to answer when the available context is insufficient.

## Architecture

The system follows a modular architecture with hybrid retrieval,
local response generation and citation validation.

![Architecture](reports/lab-1/architecture.png)

## Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python 3.11.9 |
| Vector storage | ChromaDB |
| Embedding model | all-MiniLM-L6-v2 |
| Generative model | Qwen 2.5 3B |
| LLM runtime | Ollama |
| Hybrid retrieval | Dense + BM25 + RRF |
| Data format | JSONL |
| Interface | CLI |

## Dataset

- Source: [Witcher Wiki](https://witcher.fandom.com/)
- Language: English
- Target corpus size: 1,500 documents
- Source format: MediaWiki XML dump
- Dump date: 2026-01-22
- License: CC BY-SA 3.0, unless otherwise noted

See [DATA_LICENSE.md](DATA_LICENSE.md) for licensing details,
attribution and content restrictions.

## Installation

Requirements: Python 3.11, Git and Ollama.

Clone the repository:

```bash
git clone https://github.com/NureNovomlynskyiViktor/rag-project-novomlynskyi.git
cd rag-project-novomlynskyi
```

Create a virtual environment and install dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Download the generative model:

```bash
ollama pull qwen2.5:3b
```

## Repository Structure

```text
src/          - Source code
config/       - Project configuration
reports/      - Laboratory reports and diagrams
```

## Project Status

The project is currently at the design stage.
Data processing, retrieval and generation components
will be implemented in subsequent laboratory works.

## Author

Viktor Novomlynskyi  
Group: ІПЗм-26-1  
Kharkiv National University of Radio Electronics
