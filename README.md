![Python](https://img.shields.io/badge/python-3.10-blue)
![RAG](https://img.shields.io/badge/AI-RAG-green)
![Jetson](https://img.shields.io/badge/NVIDIA-Jetson-orange)

## 📚 RAG Data Pipeline (Data Collection & Preprocessing)
---
This module implements the data ingestion and preprocessing pipeline for a Retrieval-Augmented Generation (RAG) system deployed on NVIDIA Jetson.

The pipeline collects documents from multiple sources, cleans the text, splits it into chunks, and prepares the data for embedding and vector database indexing.

This repository contains the implementation of the first two stages of the RAG pipeline.

## 🧠 RAG System Architecture
---
The full system consists of three main phases:
| Phase | Components |
|------|------|
| **OFFLINE PHASE (Build)** | Data Collection → Preprocessing → Embedding + Vector DB |
| **ONLINE PHASE (Serve)** | Retriever → Prompt + LLM → API + UI |
| **QUALITY PHASE (Evaluation)** | Evaluation → Feedback Loop |

This repository implements:

```text
Stage 1 → Data Collection
Stage 2 → Preprocessing & Chunking
```

## 🏗 Pipeline Flow
---
The implemented pipeline works as follows:

```text
Input Source (URL / file path)
     │
     ▼
Loader / Crawler (WebLoader / PDFLoader / TextLoader / MarkdownLoader)
     │
     ▼
RawDocument
     │
     ▼
Cleaner (Text normalization & cleaning)
     │
     ▼
Chunker (Text splitting)
     │
     ▼
Chunk Objects
     │
     ▼
LangChain Document → saved to data/output/<source-slug>.json
```

## 📂 Project Structure
---
```
LLM_Jetson/
│
├── main.py                  # Entry point; CLI parsing
├── requirements.txt
│
├── config/
│   └── config.json          # input_sources, save_cleaned, chunk_size, chunk_overlap
│
├── core/
│   ├── pipeline.py          # Orchestrator + loader factory + save helpers
│   ├── cleaner.py           # DocumentCleaner
│   └── chunker.py           # Chunker
│
├── loaders/
│   ├── web_loader.py        # BFS crawler
│   ├── pdf_loader.py
│   ├── text_loader.py
│   └── markdown_loader.py
│
├── models/
│   ├── raw_document.py      # RawDocument dataclass
│   └── chunk.py             # Chunk dataclass
│
├── data/
│   ├── raw/                 # Intermediate files (downloaded PDFs, HTML cache)
│   ├── cleaned/             # cleaned_documents.json (when save_cleaned=true)
│   └── output/              # Per-source LangChain Document JSON files
│
├── tests/
└── docs/
```

## 📥 Data Collection
---
The system supports multiple data sources for building the knowledge base.

Supported Inputs:

```text
Website (homepage URL)
PDF documents
TXT files
Markdown files
```

All input sources are converted into a unified internal structure called `RawDocument`.

## 📄 RawDocument Structure
---
Each document is stored in the following format:

```python
{
    doc_id: "...",   # MD5 hash of document content
    source: "...",
    title: "...",
    content: "...",
    metadata: {
        date: "...",
        language: "...",
        type: "web/pdf/text/markdown"
    }
}
```

## 🌐 Web Crawler
---
The `WebLoader` implements a Breadth-First Search (BFS) crawler to extract documents from a website.

Features:

```text
BFS crawling strategy
Internal link filtering
Duplicate URL detection
HTML parsing
Main content extraction
Automatic attachment detection
```

If the crawler encounters file links such as `PDF`, `TXT` or `Markdown` it will automatically delegate the loading process to the corresponding file loader.

## 📑 File Loaders
---
The system includes several file loaders responsible for reading different document formats and converting them into a unified `RawDocument` structure.

Supported Loaders:

```text
PDFLoader
TextLoader
MarkdownLoader
```

Each loader extracts the document content and outputs a `RawDocument` object.

## 🧹 Text Cleaning
---
Before the chunking stage, all documents are cleaned using the Cleaner module.

Cleaning Steps:

```text
1. Unicode Normalization
2. Remove HTML Noise
3. Whitespace Normalization
```

## ✂️ Chunking
---
After cleaning, documents are split into smaller segments using the `Chunker`.

Example Configuration:

```python
chunk_size = 500
chunk_overlap = 100
```

Chunk Structure:

```python
Chunk(
    doc_id: "...",
    chunk_id: "...",
    chunk_index: int,
    content: "...",
    metadata: {...}
)
```

Each chunk is then converted into a `LangChain Document` object.

## 🚀 Running the Pipeline
---

```bash
# Run with sources from config/config.json
python main.py

# Run with one or more URLs from CLI (overrides config)
python main.py https://example.com
python main.py https://example.com https://other.com

# Save cleaned docs to data/cleaned/ as well
python main.py https://example.com --save-cleaned
```

Example programmatic usage:

```python
from core.pipeline import Pipeline
from core.cleaner import DocumentCleaner
from core.chunker import Chunker

pipeline = Pipeline()

documents = pipeline.run(
    input_path_or_url="https://example.com",
    cleaner=DocumentCleaner(),
    chunker=Chunker(chunk_size=500, chunk_overlap=100)
)

print(len(documents))
```

## 📤 Output
---
The pipeline produces two types of outputs:

### 1. Cleaned Documents (optional)
Saved to `data/cleaned/cleaned_documents.json` when `save_cleaned=true`:

```python
{
    "doc_id": "...",
    "source": "...",
    "title": "...",
    "content": "...",
    "metadata": {
        "date": "...",
        "language": "...",
        "type": "web/pdf/text/markdown"
    }
}
```

### 2. LangChain Documents
Saved to `data/output/<source-slug>.json` — one file per input source, ready for:

```text
Embedding
Vector Database indexing
Information Retrieval
```
