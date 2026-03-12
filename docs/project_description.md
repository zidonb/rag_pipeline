## ITA RAG Pipeline — Full Project Description

---

## Purpose

A modular document ingestion pipeline for the **Israel Tax Authority (ITA)** RAG system. The pipeline processes tax ruling documents (החלטות מיסוי) and prepares them for semantic and keyword search, so that when a tax auditor (מפקח) describes a case, the system can retrieve the most relevant rulings and generate a grounded, cited answer.

---

## Project Location

```
work/
└── Insight/
    └── rag_pipeline/    ← project root
```

---

## Project Structure

```
rag_pipeline/
├── config.yaml                  ← all configuration (converters, paths, LLM, ES, logging)
├── pipeline.py                  ← main orchestrator — runs all steps in order
├── requirements.txt             ← dependencies for on-prem deployment
├── pipeline_status.csv          ← auto-generated — tracks processing state per file
│
├── steps/
│   ├── __init__.py
│   ├── reader.py                ← IMPLEMENTED
│   ├── converter.py             ← IMPLEMENTED
│   ├── feature_extraction.py   ← IMPLEMENTED
│   ├── pre_chunk.py             ← EMPTY PLACEHOLDER
│   ├── chunker.py               ← EMPTY PLACEHOLDER
│   ├── post_chunk.py            ← EMPTY PLACEHOLDER
│   ├── embedder.py              ← EMPTY PLACEHOLDER
│   └── indexer.py               ← EMPTY PLACEHOLDER
│
├── utils/
│   ├── __init__.py
│   ├── hebrew_utils.py          ← IMPLEMENTED
│   ├── status_tracker.py        ← IMPLEMENTED (POC — CSV, replace with SQLite later)
│   └── json_splitter.py         ← IMPLEMENTED
│
├── prompts/
│   ├── features_metadata_extraction.md   ← single strategy — full JSON prompt
│   ├── metadata_extraction.md            ← split strategy — metadata prompt
│   └── features_extraction.md            ← split strategy — features prompt
│
├── logs/                        ← auto-generated — pipeline.log written here
├── failed/
│   ├── hard_fails/              ← empty/crashed files copied here
│   ├── soft_fails/              ← garbage encoding files copied here
│   └── pipeline_fails/          ← failures in steps 3–8
├── output_md/                   ← auto-generated — markdown files saved here
└── output_features/             ← auto-generated — JSON feature files saved here
                                    (saved as 123_metadata.json + 123_features.json)
```

---

## Pipeline Flow

```
Single file or bulk folder (config.yaml)
              ↓
        pipeline.py
              ↓
┌─────────────────────────────────────────────┐
│ Step 1 — reader.py                          │
│ Validates file exists, detects format       │
│ Returns: { file_path, format, filename }    │
└─────────────────────────────────────────────┘
              ↓
┌─────────────────────────────────────────────┐
│ Step 2 — converter.py                       │
│ Converts file to markdown text              │
│ PDF → PyMuPDF (configurable)                │
│ DOCX → python-docx (configurable)           │
│ Other formats → plaintext fallback          │
│ Hebrew detection → soft_fail if garbage     │
│ Empty result → hard_fail                    │
│ Optionally saves .md to output_md/          │
└─────────────────────────────────────────────┘
              ↓
┌─────────────────────────────────────────────┐
│ Step 3 — feature_extraction.py              │
│ Calls on-prem LLM (OpenWebUI/gpt-oss-120b) │
│ Authenticates → gets bearer token          │
│ Two strategies (config: feature_extraction) │
│   single — one LLM call, full JSON,         │
│             split via json_splitter         │
│   split  — two LLM calls, one per output   │
│ Saves 123_metadata.json + 123_features.json │
│ Returns (metadata, features) tuple          │
└─────────────────────────────────────────────┘
              ↓
┌─────────────────────────────────────────────┐
│ Step 4 — pre_chunk.py          EMPTY        │
│ Negation rewriting                          │
│ Vocabulary normalization                    │
│ Formal → natural Hebrew                     │
└─────────────────────────────────────────────┘
              ↓
┌─────────────────────────────────────────────┐
│ Step 5 — chunker.py            EMPTY        │
│ Structure-aware chunking                    │
│ Based on sections from feature extraction   │
│ Target: 200-400 tokens per chunk            │
│ Each chunk inherits ruling metadata         │
└─────────────────────────────────────────────┘
              ↓
┌─────────────────────────────────────────────┐
│ Step 6 — post_chunk.py         EMPTY        │
│ Reserved for future post-processing         │
└─────────────────────────────────────────────┘
              ↓
┌─────────────────────────────────────────────┐
│ Step 7 — embedder.py           EMPTY        │
│ Multilingual Hebrew embeddings              │
│ Multiple embeddings per chunk:              │
│   - embedding_original                      │
│   - embedding_normalized                    │
│   - embedding_questions                     │
└─────────────────────────────────────────────┘
              ↓
┌─────────────────────────────────────────────┐
│ Step 8 — indexer.py            EMPTY        │
│ Indexes chunks to Elasticsearch             │
│ Skipped if dry_run: true in config          │
└─────────────────────────────────────────────┘
```

---

## Configuration (config.yaml)

```yaml
pipeline:
  single_file: null       # set to process one file
  bulk_folder: null       # set to process entire folder
  dry_run: false          # skip indexing if true

paths:
  failed_folder: "failed"
  logs_folder: "logs"
  save_markdown: true
  markdown_folder: "output_md"
  save_features: true
  features_folder: "output_features"

converters:
  pdf: "pymupdf"          # pymupdf | tika
  docx: "python-docx"     # python-docx | mammoth | tika
  default: "plaintext"    # fallback for pptx, xlsx, unknown formats

feature_extraction:
  strategy: "single"      # single | split

llm:
  host: "10.83.171.57"
  port: 8081
  model: "gpt-oss-120b"
  auth_email: "..."
  auth_password: "..."
  stream: false

elasticsearch:
  endpoint: "..."
  api_key: "..."
  index_name: "tax_rulings"

embedding:
  model: "intfloat/multilingual-e5-large"

logging:
  level: "INFO"
```

---

## Key Design Decisions

**Modular** — each step is a separate file, independently implementable and testable. Team members can implement remaining steps without touching existing code.

**Configurable** — all runtime decisions (which converter, dry run, save markdown, etc.) live in `config.yaml`, not in code.

**Single file + bulk** — pipeline runs on one file by default. Set `bulk_folder` in config for batch processing of all files in a folder.

**Idempotency** — `status_tracker.py` tracks completed files. Re-running the pipeline skips already processed files.

**Fail gracefully** — any step failure is caught, logged, file copied to the appropriate `failed/` subfolder, pipeline continues to next file in bulk mode.

**Dry run mode** — processes everything but skips Elasticsearch indexing. Safe for testing.

**Logging** — every step logs to both terminal and `logs/pipeline.log` simultaneously.

**A/B extraction strategies** — `feature_extraction.strategy` in config switches between single (one LLM call) and split (two LLM calls) for comparing extraction quality.

---

## LLM — On-Prem OpenWebUI

The pipeline uses an on-premises OpenWebUI instance with `gpt-oss-120b` model for feature extraction. Authentication is token-based:

```
POST /api/v1/auths/signin → get token
POST /api/chat/completions → call LLM
```

No external API calls — fully air-gapped compatible.

---

## Feature Extraction Output

Each ruling produces two JSON files:

- `123_metadata.json` — ruling_id, date, issued_by, tax_officer, language, subject, parties_count, parties
- `123_features.json` — law_sections, transaction, tax_details, compliance, conditions, conditions_count, tax_years_relevant, international_dimension, key_principle, facts_summary, facts, ruling_summary, attachments

The split is defined in `utils/json_splitter.py` via `METADATA_KEYS`.

---

## What's Pending

| Component | Status | Notes |
|-----------|--------|-------|
| pre_chunk.py | Empty | Negation rewriting, vocabulary normalization |
| chunker.py | Empty | Structure-aware chunking |
| post_chunk.py | Empty | Reserved, TBD |
| embedder.py | Empty | Multilingual Hebrew embeddings |
| indexer.py | Empty | Elasticsearch indexing |
| OCR pipeline | Not started | For failed_conversions files |
| Query pipeline | Not started | Separate project — retrieval + reranking + answer generation |
| status_tracker.py | POC only | Replace CSV with SQLite before production |

---

## Dockerization (Pending)

The project is **designed to be dockerized** but not yet containerized. When ready:

- All paths in `config.yaml` will map to Docker volumes
- `requirements.txt` ensures reproducible environment
- No external dependencies except on-prem LLM and Elasticsearch servers
- Single `Dockerfile` + `docker-compose.yaml` needed

Rough Docker structure:
```
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "pipeline.py"]
```

Volumes to mount:
```yaml
volumes:
  - ./input:/app/input
  - ./output_md:/app/output_md
  - ./output_features:/app/output_features
  - ./failed:/app/failed
  - ./logs:/app/logs
```

---

## Tech Stack

| Purpose | Tool |
|---------|------|
| PDF extraction | PyMuPDF |
| Word extraction | python-docx |
| Universal fallback | plaintext reader (built-in) |
| Optional converters | mammoth, Apache Tika (if available) |
| LLM enrichment | OpenWebUI + gpt-oss-120b (on-prem) |
| Hebrew embeddings | intfloat/multilingual-e5-large (pending) |
| Storage + search | Elasticsearch Cloud Serverless (pending) |
| Configuration | PyYAML |
| Logging | Python logging module |
| Status tracking | CSV (POC) → SQLite (production) |
| Containerization | Docker (pending) |
