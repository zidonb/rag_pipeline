# ITA RAG Pipeline

A modular document ingestion pipeline for the **Israel Tax Authority (ITA)** RAG system.
Processes Hebrew tax ruling documents and indexes them into Elasticsearch for semantic and keyword search.

## Pipeline Steps

| Step | File | Status |
|------|------|--------|
| 1. Read | `steps/reader.py` | Done |
| 2. Convert to Markdown | `steps/converter.py` | Done |
| 3. Feature Extraction (LLM) | `steps/feature_extraction.py` | Done |
| 4. Pre-chunk Processing | `steps/pre_chunk.py` | Placeholder |
| 5. Chunking | `steps/chunker.py` | Placeholder |
| 6. Post-chunk Processing | `steps/post_chunk.py` | Placeholder |
| 7. Embed | `steps/embedder.py` | Placeholder |
| 8. Index to Elasticsearch | `steps/indexer.py` | Placeholder |

## Project Structure

```
rag_pipeline/
├── pipeline.py               <- main orchestrator
├── config.yaml               <- all configuration
├── requirements.txt
├── steps/                    <- one file per pipeline step
├── utils/                    <- hebrew_utils, status_tracker
├── prompts/                  <- LLM prompt templates
├── logs/                     <- pipeline.log (auto-generated)
├── output_md/                <- converted markdown files
├── output_features/          <- extracted JSON features
└── failed/
    ├── hard_fails/           <- empty or unreadable files
    ├── soft_fails/           <- garbage encoding
    └── pipeline_fails/       <- failures in steps 3-8
```

## Setup

Requirements: Python 3.11+

```bash
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Configuration

All runtime settings are in `config.yaml`.

```yaml
pipeline:
  single_file: "rulings/my_file.pdf"
  bulk_folder: null
  dry_run: false

converters:
  pdf: "pymupdf"
  docx: "python-docx"
  default: "plaintext"

llm:
  host: "YOUR_LLM_HOST"
  port: 8081
  model: "gpt-oss-120b"
  auth_email: "YOUR_EMAIL"
  auth_password: "YOUR_PASSWORD"

elasticsearch:
  endpoint: "YOUR_ES_ENDPOINT"
  api_key: "YOUR_ES_API_KEY"
  index_name: "tax_rulings"
```

> Never commit real credentials. Keep placeholders in the committed config.yaml.

## Running

```bash
.venv\Scripts\Activate.ps1
python pipeline.py
```

Logs are written to both terminal and `logs/pipeline.log`.
Failed files are copied to the appropriate subfolder under `failed/`.
Set `dry_run: true` to run the full pipeline without writing to Elasticsearch.
