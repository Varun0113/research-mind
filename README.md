# Research Mind

> **ResearchMind NLP Studio — Intelligent Research Paper Analysis, Comparison, Visualization, and Paper-Grounded Q&A System using Natural Language Processing**

---

## Table of Contents

1. [Project Vision](#1-project-vision)
2. [Business Problem](#2-business-problem)
3. [Objectives](#3-objectives)
4. [Features](#4-features)
5. [Technology Stack](#5-technology-stack)
6. [Folder Structure](#6-folder-structure)
7. [System Workflow](#7-system-workflow)
8. [NLP Pipeline](#8-nlp-pipeline)
9. [Comparison Engine](#9-comparison-engine)
10. [Visualizations](#10-visualizations)
11. [Downloads and Exports](#11-downloads-and-exports)
12. [Installation and Setup](#12-installation-and-setup)
13. [Running the Application](#13-running-the-application)
14. [API Endpoints Overview](#14-api-endpoints-overview)
15. [Testing and Verification](#15-testing-and-verification)
16. [Future Scope](#16-future-scope)
17. [Project Documentation Assets](#17-project-documentation-assets)

---

## 1. Project Vision

**Research Mind** (also branded in the UI as **ResearchMind NLP Studio**) is a **locally-hosted, NLP-first web application** built around a **Single Dashboard Workspace** that transforms raw research papers and pasted academic text into structured, comparable, and exportable intelligence.

The platform ingests PDF research papers (or pasted text), runs them through a local Natural Language Processing pipeline, and surfaces structured insights — executive paper overview and research motive, extractive summarization, key findings, experimental metrics, architecture and conclusion analysis, extracted visual figures/diagrams, keyword extraction, named entity recognition, topic modeling, multi-paper comparison, and strict paper-grounded RAG chat assistance — through a unified browser-based workspace.

> This project is a **demonstration of local NLP intelligence**. It operates without external cloud LLM APIs or database infrastructure, prioritizing transparent, source-backed text analysis with page and section provenance.

---

## 2. Business Problem

Researchers, students, and analysts face a growing problem: **information overload**.

| Pain Point | Impact |
|:---|:---|
| Thousands of research papers published monthly | Impossible to read everything manually |
| Disconnected tools for reading, analysis, and comparison | Insights remain fragmented across multiple screens |
| Keyword-based search misses conceptual relationships | Critical findings get missed |
| Manual summarization is slow and inconsistent | Hours wasted per paper |
| No easy way to identify overlap between papers | Duplicated research effort |

Research Mind solves this by unifying the entire workflow — from PDF upload or text ingestion to structured NLP analysis, visual diagram extraction, paper-grounded Q&A, paper-to-paper comparison, and multi-format report export — inside a single Dashboard workspace.

---

## 3. Objectives

### Primary Objectives

1. **Provide a Unified Workspace** — centralize upload, paper library management, analytics, chat, comparison, visualizations, and report export within a single Dashboard interface.
2. **Automate PDF Ingestion** — extract block-ordered, page-aware text and metadata from multi-page research PDFs using PyMuPDF (`fitz`).
3. **Run Complete Local NLP Analysis** — sentence segmentation, tokenization, stopword removal, lemmatization, POS tagging, normalized NER, TF-IDF keyphrase extraction, and word frequency analysis.
4. **Generate Source-Backed Summaries & Overviews** — produce document-wide extractive summaries with page diversity and an extractive Paper Overview (topic, motive, objective, contributions, findings, conclusion).
5. **Extract Structural Intelligence & Visual Figures** — parse document section trees, detect architecture/methodology and conclusion/future-work sections, extract quantitative metrics, and extract validated PDF figure/diagram PNGs.
6. **Enable Paper-to-Paper Comparison** — measure keyword Jaccard similarity, TF-IDF cosine similarity, optional semantic embedding similarity, entity overlap, topic alignment, and POS/statistics differences between two papers.
7. **Provide Paper-Grounded RAG Assistance** — answer user questions using an in-memory TF-IDF chunk retrieval index with page/section citations and strict refusal when unsupported by the uploaded paper.
8. **Visualize NLP Insights** — render interactive Recharts and Plotly visualizations for frequencies, entities, topics, POS tags, and similarity matrices.
9. **Export Structured Reports** — download complete analysis (and optional comparison) reports in **PDF**, **DOCX**, **CSV (ZIP bundle)**, or **JSON**.

---

## 4. Features

| Feature | Description |
|:---|:---|
| **Single Dashboard Workspace** | Unified React interface with collapsible sidebar navigation across Dashboard, Papers, Analytics subsections, Compare, Charts, Reports, and Research Chat (plus light/dark theme toggle) |
| **PDF Upload & Pasted Text Ingestion** | Drag-and-drop PDF upload (with extension, MIME type, size, and `%PDF` signature validation), pasted text submission (`/api/analyze-text`), and real-time background processing status polling |
| **Paper Library Management** | List uploaded papers, rename titles, view processing history, download original PDF/text, and perform single, bulk, or full cascade deletion |
| **Executive Paper Overview & Extractive Summary** | 100% source-backed extraction of research motive, primary objective, key contributions, empirical findings, and document-wide page-diverse TF-IDF summary |
| **Architecture, Findings, Metrics & Conclusion Tabs** | Dedicated structural views for document hierarchy tree, key findings, extracted quantitative metrics, methodology/architecture sections, validated visual diagrams, and conclusion/limitations/future work |
| **Keyword, NER, POS & Topic Engines** | Multi-gram TF-IDF keyphrases, normalized spaCy NER with page/section provenance, POS tag distribution, and scikit-learn LDA topic modeling |
| **Strict Paper-Grounded RAG Chat** | Local TF-IDF chunk retrieval and metadata lookup assistant returning evidence quotes, page/section citations, and clear refusals without external LLM calls |
| **Comparison Workspace** | Side-by-side comparison of two analyzed papers with similarity scores, shared/unique keywords, entity overlap table, topic alignment, POS comparison, and radar/heatmap charts |
| **Export Panel** | Server-side on-demand export to **PDF** (ReportLab), **DOCX** (python-docx), **CSV** (ZIP bundle of structured CSVs), and **JSON**, with optional comparison inclusion |

---

## 5. Technology Stack

### Frontend

| Technology | Role |
|:---|:---|
| **React 18 + TypeScript** | Component-based UI framework with strict type safety |
| **Vite** | Fast HMR development server, proxy (`/api` -> `127.0.0.1:8000`), and bundler |
| **Tailwind CSS** | Utility-first styling integrated with custom CSS design tokens (`tokens.css`) |
| **React Router DOM** | Client-side routing |
| **Recharts** | Word frequency, keyword, entity donut, POS, and radar comparison charts |
| **Plotly.js (`react-plotly.js`)** | Topic bubble plots and similarity heatmaps |
| **Axios** | Typed REST API client with upload progress tracking |
| **Lucide React & Material Symbols** | UI icons |

### Backend

| Technology | Role |
|:---|:---|
| **FastAPI + Uvicorn** | Async-capable REST API framework with automatic OpenAPI docs |
| **Python 3.11+** | Core backend language |
| **Pydantic v2 & pydantic-settings** | Request/response schemas and `.env` configuration |
| **PyMuPDF (`fitz`)** | Page-aware text, metadata, and visual diagram/figure extraction |
| **spaCy (`en_core_web_sm`)** | Tokenization, lemmatization, POS tagging, and Named Entity Recognition |
| **NLTK** | Sentence tokenization (`punkt`, `punkt_tab`) and English stopwords |
| **scikit-learn & NumPy** | TF-IDF keyword/RAG vectorization, LDA topic modeling, cosine similarity |
| **SentenceTransformers** | Optional semantic embedding similarity with automatic TF-IDF cosine fallback |
| **ReportLab** | Multi-section PDF report generation |
| **python-docx** | Styled Word (`.docx`) report generation |
| **Python `csv`, `zipfile`, `json`** | Structured CSV ZIP archive and JSON export generation |
| **Pytest & HTTPX** | Automated backend API and NLP unit/integration testing |

### Storage

| Layer | Detail |
|:---|:---|
| **Upload & Diagram Storage** | Local filesystem (`backend/uploads/` and `backend/uploads/diagrams/`) keyed by UUID |
| **Export Output Directory** | Local filesystem (`backend/exports/`) and streamed download responses |
| **In-Memory Stores** | Singleton dictionaries (`paper_store`, `analysis_store`, `comparison_store`, `status_store`, `history_store`, `architecture_store`, `conclusion_store`, `rag_store`) with disk re-hydration fallback for uploaded PDFs |
| **No Database** | No SQL, NoSQL, or external cloud storage required |

---

## 6. Folder Structure

```text
ResearchMind/
├── backend/
│   ├── app/
│   │   ├── main.py                      # FastAPI entry point, CORS, static /uploads, health & diagram routes
│   │   ├── config.py                    # Pydantic Settings loaded from backend/.env
│   │   ├── store.py                     # In-memory singleton stores & PaperRecord dataclass
│   │   ├── api/                         # Route handlers (/api/*)
│   │   │   ├── upload.py                # Upload PDF, analyze text, status polling, library CRUD, diagrams
│   │   │   ├── analysis.py              # Get analysis, status, and force re-analyze
│   │   │   ├── comparison.py            # Multi-dimensional two-paper comparison
│   │   │   ├── visualization.py         # Chart-ready visualization payloads
│   │   │   ├── chat.py                  # Paper-grounded RAG chat endpoint
│   │   │   └── export.py                # PDF, CSV (ZIP), DOCX, and JSON export streaming
│   │   ├── models/                      # Pydantic v2 schemas
│   │   │   ├── analysis.py
│   │   │   ├── architecture.py
│   │   │   ├── chat.py
│   │   │   ├── comparison.py
│   │   │   ├── conclusion.py
│   │   │   ├── diagram.py
│   │   │   ├── export.py
│   │   │   ├── paper.py
│   │   │   └── structure.py
│   │   ├── nlp/                         # Single-responsibility NLP modules
│   │   │   ├── architecture_analyzer.py # Architecture & methodology section detection
│   │   │   ├── cleaner.py               # Page-aware text cleaning & paragraph reconstruction
│   │   │   ├── conclusion_analyzer.py   # Conclusion, limitations, future work & takeaways
│   │   │   ├── diagram_extractor.py     # Validated PDF figure/diagram extraction
│   │   │   ├── extractor.py             # PyMuPDF block-ordered PDF extraction
│   │   │   ├── findings_analyzer.py     # Key findings & quantitative result metrics
│   │   │   ├── keyword_extractor.py     # Multi-gram TF-IDF keyword extraction
│   │   │   ├── lemmatizer.py            # Word lemmatization
│   │   │   ├── ner.py                   # Normalized & validated NER with page tracking
│   │   │   ├── paper_overview.py        # Source-backed paper motive, objective & contributions
│   │   │   ├── pos_tagger.py            # POS tag distribution
│   │   │   ├── rag_engine.py            # In-memory TF-IDF RAG indexing & grounded Q&A
│   │   │   ├── section_detector.py      # Academic section segmentation
│   │   │   ├── sentence_validator.py    # Sentence integrity checks
│   │   │   ├── similarity.py            # Jaccard, TF-IDF cosine, and semantic similarity
│   │   │   ├── statistics.py            # Word, sentence, lexical diversity & reading time metrics
│   │   │   ├── stopwords.py             # NLTK + academic stopword filtering
│   │   │   ├── structure_parser.py      # Hierarchical document structure tree builder
│   │   │   ├── summarizer.py            # Section-aware extractive TF-IDF summarizer
│   │   │   ├── tokenizer.py             # Scientific sentence & word tokenization
│   │   │   └── topic_modeler.py         # scikit-learn LDA topic modeling
│   │   ├── services/                    # Service orchestration layer
│   │   │   ├── architecture_service.py
│   │   │   ├── chat_service.py
│   │   │   ├── comparison_service.py
│   │   │   ├── conclusion_service.py
│   │   │   ├── export_service.py
│   │   │   ├── nlp_service.py
│   │   │   ├── pdf_service.py
│   │   │   └── visualization_service.py
│   │   └── utils/
│   │       └── file_utils.py
│   ├── tests/                           # Pytest unit & API integration tests + fixtures
│   ├── uploads/                         # Runtime PDF & diagram directory (gitignored except .gitkeep)
│   ├── exports/                         # Runtime export directory (gitignored except .gitkeep)
│   ├── pytest.ini
│   ├── requirements.txt
│   └── setup.cfg
├── frontend/
│   ├── public/
│   │   └── favicon.svg
│   ├── src/
│   │   ├── main.tsx
│   │   ├── App.tsx
│   │   ├── pages/                       # Dashboard & workspace page views
│   │   ├── components/
│   │   │   ├── analysis/                # Overview, summary, keywords, NER, findings, architecture, conclusion
│   │   │   ├── charts/                  # Recharts & Plotly chart components
│   │   │   ├── chat/                    # Research chat panel & message history
│   │   │   ├── comparison/              # Multi-paper comparison views
│   │   │   ├── export/                  # Report format selector & preview panel
│   │   │   ├── layout/                  # Navbar, Sidebar, PageWrapper
│   │   │   ├── shared/                  # Reusable UI primitives
│   │   │   └── upload/                  # DropZone, FileQueue, PaperLibrary, UploadProgressBar
│   │   ├── hooks/
│   │   ├── services/
│   │   │   └── api.ts                   # Typed Axios API client
│   │   ├── store/                       # PapersContext & ThemeContext
│   │   ├── styles/                      # Design tokens, globals, chart theme
│   │   └── types/                       # TypeScript interfaces
│   ├── index.html
│   ├── package.json
│   ├── postcss.config.js
│   ├── tailwind.config.js
│   ├── tsconfig.json
│   └── vite.config.ts
├── cmd.txt                              # Quick dev startup commands
├── test_backend_connection.py           # Live backend smoke-test script
├── nlp_doc.pdf                          # Project documentation report (PDF)
├── ResearchMind_NLP_Studio_Presentation.pptx # Project presentation slides
└── README.md
```

---

## 7. System Workflow

```text
User uploads PDF or submits text (Dashboard Workspace)
      |
      v
FastAPI Endpoint (POST /api/upload or POST /api/analyze-text)
      |
      v
Validation (extension, MIME type, size limit, %PDF signature)
      |
  +---+---+
  |       |
Valid   Invalid -> HTTP 400 / 413 / 415 / 422 Error Response
  |
  v
Save PDF (backend/uploads/{paper_id}.pdf) & Initialize Background Task
      |
      v
PDF Extraction (PyMuPDF) -> Page-Aware Text Cleaning -> 14-Stage NLP Pipeline
      |
      v
In-Memory Analysis & RAG Stores (polled via GET /api/status/{paper_id})
      |
      v
Dashboard Central Workspace
  ├── Papers Library     (Metadata, rename, history, original download, delete)
  ├── Analytics          (Overview, Summary, Keywords, NER, Topics, Structure, Findings, Architecture, Conclusion)
  ├── Visualizations     (Word Freq, Keywords, Entity Donut, POS, Topic Bubbles, Radar, Heatmap)
  ├── Research Chat      (Strict Paper-Grounded TF-IDF RAG Q&A with page/section citations)
  ├── Comparison Engine  (Jaccard, Cosine, Semantic, Entity Overlap, Topic Alignment)
  └── Export Panel       (PDF, DOCX, CSV ZIP Bundle, JSON)
```

---

## 8. NLP Pipeline

Every uploaded paper passes through the orchestrated pipeline in `NLPService.analyze_paper`:

```text
Raw Cleaned Text -> Sentence Segmentation & Tokenization -> Stopword Removal & Lemmatization
  -> POS Tagging -> Normalized & Validated NER -> TF-IDF Keyphrase Extraction
  -> LDA Topic Modeling -> Document-Wide Extractive Summarization -> Text Statistics
  -> Validated Visual Diagram Extraction -> Document Structure Tree Parsing
  -> Key Findings & Metrics Extraction -> Architecture Analysis -> Conclusion Analysis
  -> Extractive Paper Overview -> Paper-Grounded RAG Index Construction -> AnalysisResult
```

### NLP Stage Summary

| Stage | Module / Library | Output |
|:---|:---|:---|
| Text Extraction | `extractor.py` (PyMuPDF) | Page-aware raw text, blocks, and PDF metadata |
| Cleaning | `cleaner.py` | Cleaned per-page text and reconstructed paragraphs |
| Sentence & Word Tokenization | `tokenizer.py` (NLTK + spaCy) | Scientific sentence list and word tokens |
| Stopword Filtering & Lemmatization | `stopwords.py`, `lemmatizer.py` | Filtered clean lemmas |
| POS Tagging | `pos_tagger.py` (spaCy) | Part-of-speech distribution |
| Named Entity Recognition | `ner.py` (spaCy `en_core_web_sm`) | Normalized entities (`PERSON`, `ORG`, `GPE`, `DATE`, `PRODUCT`, etc.) with page/section tracking |
| Keyword Extraction | `keyword_extractor.py` (scikit-learn TF-IDF) | Top N multi-gram technical keyphrases with scores |
| Topic Modeling | `topic_modeler.py` (scikit-learn LDA) | Top N latent topics with keywords and weights |
| Extractive Summarization | `summarizer.py` | Section-aware, page-diverse verbatim summary sentences |
| Visual Diagram Extraction | `diagram_extractor.py` (PyMuPDF) | Validated figure/diagram PNGs served via `/api/diagrams/{filename}` |
| Structure, Findings, Architecture & Conclusion | `structure_parser.py`, `findings_analyzer.py`, `architecture_analyzer.py`, `conclusion_analyzer.py` | Section hierarchy, findings, metrics, architecture sections, takeaways & limitations |
| Paper Overview | `paper_overview.py` | Research motive, primary objective, contributions, findings, conclusion |
| RAG Indexing & Q&A | `rag_engine.py` (scikit-learn TF-IDF) | Page/section-aware chunks with citation-backed grounded answers |

---

## 9. Comparison Engine

When a user selects two analyzed papers in the Comparison Workspace (`POST /api/compare`):

| Metric | Method | Interpretation |
|:---|:---|:---|
| **Keyword Jaccard Similarity** | `\|A intersect B\| / \|A union B\|` | `0` = no overlap, `1` = identical keyword sets |
| **Cosine Similarity** | Unified TF-IDF vectors | Topical closeness score from `0` to `1` |
| **Semantic Similarity** | SentenceTransformers embeddings (falls back to TF-IDF cosine if unavailable) | Meaning-level document similarity |
| **Entity Overlap** | Shared named entities grouped by entity label | Common organizations, people, products, and locations |
| **Topic Alignment** | Keyword overlap across LDA topics | Thematic alignment between papers |
| **POS & Statistics Comparison** | Side-by-side grammatical and readability metrics | Structural comparison across documents |

---

## 10. Visualizations

Surfaced inside the Dashboard's Analytics and Charts workspaces (`GET /api/visualize/{paper_id}` and frontend chart components):

| Chart | Library | Data |
|:---|:---|:---|
| **Word Frequency Bar Chart** | Recharts | Top lemmatized token frequencies |
| **TF-IDF Keyword Chart** | Recharts | Top keyphrases ranked by TF-IDF score |
| **Entity Type Distribution** | Recharts (Donut) | NER entity label counts |
| **POS Tag Distribution** | Recharts (Bar / Stacked Bar) | Part-of-speech tag breakdown |
| **Topic Chart & Bubble Plot** | Recharts / Plotly | LDA topic weights and keyword bubbles |
| **Statistics Overview** | Recharts | Key document volume & diversity metrics |
| **Similarity Heatmap** | Plotly | Paper-to-paper similarity matrix |
| **Comparison Radar Chart** | Recharts | Multi-dimensional paper comparison scores |

---

## 11. Downloads and Exports

Triggered from the Dashboard Export Panel via `GET /api/export/{paper_id}?format=pdf|csv|docx|json&include_comparison=false|true`:

| Format | Content | Implementation |
|:---|:---|:---|
| **PDF Report** (`pdf`) | Multi-section formatted report with overview, summary, tables, and optional comparison | ReportLab (`NumberedCanvas`) |
| **DOCX Report** (`docx`) | Structured Word document with headings, styled tables, and metadata | `python-docx` |
| **CSV Archive** (`csv`) | ZIP bundle containing structured CSV tables (keywords, entities, topics, statistics, findings, etc.) | Python `csv` + `zipfile` |
| **JSON Export** (`json`) | Complete nested `AnalysisResult` (and optional `ComparisonResult`) JSON payload | Python `json` |

All exports are generated server-side on demand and streamed directly to the browser.

---

## 12. Installation and Setup

### Prerequisites

- **Python** 3.11 or higher
- **Node.js** 18+ (tested with Node 24 / npm 11) and **npm**

### 1. Clone the Repository

```bash
git clone https://github.com/Varun0113/research-mind.git
cd research-mind
```

### 2. Backend Setup

```bash
cd backend

# Create and activate a virtual environment
python -m venv venv

# Windows (PowerShell)
.\venv\Scripts\Activate.ps1
# macOS / Linux
# source venv/bin/activate

# Install Python dependencies
pip install -r requirements.txt

# Download the required spaCy language model
python -m spacy download en_core_web_sm
```

> **Note:** NLTK resources (`punkt`, `punkt_tab`, `stopwords`) are automatically downloaded on startup if not already cached locally.

#### Optional Backend Environment Configuration (`backend/.env`)

The backend uses `pydantic-settings` with sensible defaults in `backend/app/config.py`. If needed, create `backend/.env` (excluded from Git):

```env
APP_NAME="ResearchMind NLP Studio"
UPLOAD_DIR=uploads
EXPORT_DIR=exports
MAX_UPLOAD_SIZE_MB=50
ALLOWED_ORIGINS=["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:5174", "http://127.0.0.1:5174", "http://localhost:3000", "http://127.0.0.1:3000"]
SPACY_MODEL=en_core_web_sm
N_KEYWORDS=20
N_TOPICS=5
N_SUMMARY_SENTENCES=5
```

### 3. Frontend Setup

```bash
cd ../frontend
npm install
```

#### Optional Frontend Environment Configuration (`frontend/.env`)

Defaults to `http://localhost:8000/api` (and Vite proxies `/api` to `http://127.0.0.1:8000`). To override, create `frontend/.env` (excluded from Git):

```env
VITE_API_URL=http://localhost:8000
VITE_API_BASE_URL=http://localhost:8000/api
```

---

## 13. Running the Application

Run the backend and frontend in two separate terminals (also listed in `cmd.txt`):

### Terminal 1 — Backend (FastAPI)

```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

- API base URL: `http://localhost:8000`
- Interactive Swagger docs: `http://localhost:8000/docs`

### Terminal 2 — Frontend (React + Vite)

```bash
cd frontend
npm run dev
```

- Web UI URL: `http://localhost:5173`

---

## 14. API Endpoints Overview

| Method | Endpoint | Description |
|:---|:---|:---|
| `GET` | `/api/health` | Backend health check |
| `POST` | `/api/upload` | Upload PDF and trigger background NLP pipeline |
| `POST` | `/api/analyze-text` | Submit pasted text for background NLP analysis |
| `GET` | `/api/status/{paper_id}` | Poll real-time processing progress & stage |
| `GET` | `/api/papers` | List all uploaded papers |
| `PATCH` | `/api/papers/{paper_id}` | Rename paper title |
| `GET` | `/api/papers/{paper_id}/download` | Download original uploaded PDF or text |
| `GET` | `/api/papers/{paper_id}/history` | Retrieve processing event log |
| `DELETE` | `/api/papers/{paper_id}` | Delete a single paper and associated caches/files |
| `DELETE` | `/api/papers` | Bulk delete papers by IDs |
| `DELETE` | `/api/papers/all` | Delete all papers and clear stores |
| `GET` | `/api/analysis/{paper_id}` | Retrieve complete `AnalysisResult` |
| `GET` | `/api/analysis/status/{paper_id}` | Alias for processing status polling |
| `POST` | `/api/analysis/{paper_id}/reanalyze` | Force re-analysis and refresh cache |
| `POST` | `/api/compare` | Compare two analyzed papers |
| `GET` | `/api/visualize/{paper_id}?chart=...` | Retrieve chart data (`word_freq`, `keywords`, `pos`, `topics`, `radar`, `stats`) |
| `POST` | `/api/chat` | Ask paper-grounded RAG questions |
| `GET` | `/api/export/{paper_id}?format=...` | Download report (`pdf`, `csv`, `docx`, `json`) |
| `GET` | `/api/diagrams/{filename}` | Serve extracted PDF diagram PNG artifacts |

---

## 15. Testing and Verification

### Backend Automated Tests (`pytest`)

```bash
cd backend
pytest
```

### Frontend Type-Check and Production Build

```bash
cd frontend
npx tsc --noEmit
npm run build
```

### Live Server Smoke Test

With the backend running on port `8000`, run from the project root:

```bash
python test_backend_connection.py
```

---

## 16. Future Scope

| Enhancement | Description |
|:---|:---|
| Abstractive Summarization | Optional transformer-based (BART/T5) abstractive summarization alongside extractive mode |
| Citation Network | Extract and visualize paper citation graphs |
| Multi-Paper Clustering | K-Means clustering across larger paper collections |
| Dense Vector Search | Hybrid dense + TF-IDF semantic retrieval using FAISS + SentenceTransformers |
| Persistent Storage | Optional database persistence across server restarts |

---

## 17. Project Documentation Assets

- **[nlp_doc.pdf](./nlp_doc.pdf)** — Comprehensive project documentation report
- **[ResearchMind_NLP_Studio_Presentation.pptx](./ResearchMind_NLP_Studio_Presentation.pptx)** — 19-slide project overview presentation

---

> **Version:** 1.1.0 | **Status:** Active — Single Dashboard Workspace Architecture
> **Stack:** FastAPI, PyMuPDF, spaCy, NLTK, scikit-learn, ReportLab, python-docx, React, TypeScript, Vite, Tailwind CSS
