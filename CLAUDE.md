# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

RAG data pipeline for NVIDIA Jetson (Python 3.10). Implements **Stage 1 (Data Collection)** and **Stage 2 (Preprocessing & Chunking)** of a RAG system. The output is LangChain `Document` objects saved to `data/output/`, ready for embedding and vector DB indexing.

The full RAG system has three phases (only the first two are in this repo):
- **OFFLINE**: Data Collection → Preprocessing → Embedding + Vector DB
- **ONLINE**: Retriever → Prompt + LLM → API + UI
- **QUALITY**: Evaluation → Feedback Loop

## Running the Pipeline

```bash
# Install dependencies
pip install -r requirements.txt

# Run with sources from config/config.json
python main.py

# Run with one or more URLs from CLI (overrides config)
python main.py https://example.com
python main.py https://example.com https://other.com

# Save cleaned docs to data/cleaned/ as well
python main.py https://example.com --save-cleaned
```

Input sources are configured in [config/config.json](config/config.json) under `pipeline_settings.input_sources`. CLI URLs take priority over config. Set `save_cleaned: true` in config (or pass `--save-cleaned`) to persist cleaned docs to `data/cleaned/cleaned_documents.json`.

Each run saves one JSON file per source to `data/output/`, named after the source slug (e.g. `sach-giao-khoa-toan-12.json`).

To use `Pipeline` directly:
```python
from core.pipeline import Pipeline
from core.cleaner import DocumentCleaner
from core.chunker import Chunker

docs = Pipeline().run(
    input_path_or_url="https://example.com",
    cleaner=DocumentCleaner(),
    chunker=Chunker(chunk_size=500, chunk_overlap=100)
)
```

## Architecture

The data flow is strictly linear with no cycles:

```
Input source (URL / file path)
    → Pipeline.get_loader()          # factory: routes to WebLoader / PDFLoader / TextLoader / MarkdownLoader
    → loader.load()                  # returns List[RawDocument]
    → DocumentCleaner.clean()        # mutates RawDocument.content in-place, type-specific branches
    → Chunker.chunk_document()       # returns List[Chunk] per doc; uses RecursiveCharacterTextSplitter
    → Chunk.to_langchain_document()  # converts to LangChain Document with merged metadata
    → Pipeline.save_output_docs()    # writes data/output/<slug>.json
```

### Key classes and their responsibilities

| Class | File | Role |
|-------|------|------|
| `Pipeline` | [core/pipeline.py](core/pipeline.py) | Orchestrates load → clean → chunk → convert → save; loader factory |
| `DocumentCleaner` | [core/cleaner.py](core/cleaner.py) | Unicode NFC → type-specific cleaning → whitespace normalization |
| `Chunker` | [core/chunker.py](core/chunker.py) | Wraps `RecursiveCharacterTextSplitter`; produces `Chunk` objects |
| `RawDocument` | [models/raw_document.py](models/raw_document.py) | Dataclass; auto-generates `doc_id` (MD5 of **content**), detects type from source string |
| `Chunk` | [models/chunk.py](models/chunk.py) | Dataclass; `to_langchain_document()` merges chunk fields with doc metadata |
| `WebLoader` | [loaders/web_loader.py](loaders/web_loader.py) | BFS crawler; delegates PDF/TXT/MD links to file loaders |

### Loader routing logic (in `Pipeline.get_loader`)

- `http*` + `.pdf` / `.txt` / `.md` extension → respective file loader
- `http*` (no file extension) → `WebLoader`
- local path → file loader by extension
- No other types are supported; raises `ValueError`

### Output file naming (`Pipeline._source_to_filename`)

- URL → last non-empty path segment, extension stripped and sanitized: `https://example.com/foo/bar.html` → `bar.json`
- Local file → filename stem: `report.pdf` → `report.json`

### Metadata flow

`RawDocument.metadata` carries `{date, language, type}`. `Chunker.chunk_document()` copies this dict into each `Chunk.metadata`. `Chunk.to_langchain_document()` merges chunk fields (`doc_id`, `chunk_id`, `chunk_index`, `source`, `title`) with the doc metadata into LangChain `Document.metadata`.

## Project Structure

```
├── main.py              # Entry point; CLI parsing (argparse)
├── config/
│   └── config.json      # input_sources, save_cleaned, chunk_size, chunk_overlap
├── core/
│   ├── pipeline.py      # Pipeline orchestrator + save helpers
│   ├── cleaner.py       # DocumentCleaner
│   └── chunker.py       # Chunker
├── loaders/             # WebLoader, PDFLoader, TextLoader, MarkdownLoader
├── models/              # RawDocument, Chunk dataclasses
├── data/
│   ├── raw/             # Intermediate files (downloaded PDFs, HTML cache)
│   ├── cleaned/         # cleaned_documents.json (when save_cleaned=true)
│   └── output/          # Per-source LangChain Document JSON files
├── tests/
└── docs/
```

## Known Issues and Planned Improvements

From [docs/feedback.md](docs/feedback.md) — issues that are still open:

**High priority:**
- Web crawl is synchronous (I/O blocking) — target: async HTTP fetching with 5–10 concurrent pages
- No rate limiting / retry logic — risks HTTP 429 errors

**Design improvements to consider:**
- Replace BFS with sitemap.xml discovery (`/sitemap.xml`, `/sitemap_index.xml`, `/robots.txt`)
- Replace manual BeautifulSoup boilerplate removal with `trafilatura`
- Semantic chunking instead of fixed character-count chunking (important for math content)
