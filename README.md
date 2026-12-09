# Mini Dev Docs

**A local RAG-based AI assistant for querying technical documentation.**

Mini Dev Docs is a personal engineering project focused on building a documentation-grounded AI assistant. Instead of relying solely on an LLM's pre-trained knowledge, the system retrieves relevant information from a controlled documentation source.

The main objective is to provide reliable, context-based answers or explicitly acknowledge when the available documentation does not contain enough information.

The project explores Retrieval-Augmented Generation (RAG), local model inference, document processing, vector search, full-text search, reranking, and LLM evaluation.

## Problem Statement

Large Language Models can generate outdated or incorrect information, recommend deprecated APIs, and confidently present unsupported solutions.

This is particularly problematic when working with technical documentation, where framework versions, APIs, and recommended approaches change over time.

Mini Dev Docs aims to address this problem by grounding answers in a controlled documentation source and introducing retrieval and evaluation mechanisms before generating a response.

The core principle is:

**An unsupported answer is worse than an honest refusal.**

## Project Vision

The planned system follows this workflow:

1. **Documentation Ingestion** — Discover and load local Markdown documentation.
2. **Text Processing** — Clean documents and split them into context-aware chunks.
3. **Embedding Generation** — Convert document chunks into vector representations using a local embedding model.
4. **Vector Storage** — Store document chunks, embeddings, and metadata in PostgreSQL with pgvector.
5. **Retrieval** — Find relevant documentation using vector similarity search and PostgreSQL full-text search.
6. **Reranking** — Re-evaluate retrieved documents using a dedicated reranker model.
7. **Context Construction** — Prepare the most relevant documentation fragments for the LLM.
8. **Answer Generation** — Generate an answer using a local LLM through Ollama.
9. **Answer Evaluation** — Evaluate the generated answer using an LLM-as-a-Judge approach.
10. **Response** — Return a supported answer or refuse to answer when the available documentation is insufficient.

The final system is intended to prioritize factual grounding, traceability, and reliability over generating an answer at any cost.

## Architecture

### 1. Document Ingestion Pipeline

The ingestion pipeline processes local Markdown documentation and stores its processed chunks and embeddings in PostgreSQL.

```text
Local Markdown Documentation
           |
           v
      File Discovery
           |
           v
     Document Cleaning
           |
           v
  Markdown Header Splitting
           |
           v
 Recursive Character Splitting
           |
           v
    Embedding Generation
           |
           v
    PostgreSQL + pgvector
```

The pipeline preserves document metadata, including file information and Markdown headers, to retain the original document structure and provide additional context during retrieval.

### 2. Retrieval Pipeline

The retrieval layer is responsible for finding documentation relevant to the user's query.

Two retrieval methods have been implemented:

**Vector Search**

1. The user's query is converted into an embedding using `nomic-embed-text`.
2. PostgreSQL with pgvector compares the query embedding against stored document embeddings.
3. The requested number of documents is retrieved.
4. The retrieved documents are passed to the reranker.
5. The reranker evaluates the relevance of each document and produces a score.

**Keyword Search**

PostgreSQL full-text search is used to find documents based on textual matches.

The implementation uses `websearch_to_tsquery`, which allows search queries to follow a web-search-like syntax.

**Current limitation:** Vector Search and Keyword Search are currently implemented as separate retrieval methods. Their results are not yet combined into a unified retrieval pipeline.

### 3. Reranking

Vector similarity alone does not guarantee that a retrieved document is the most relevant one for a particular question.

To introduce an additional relevance assessment stage, the project uses:

**BAAI BGE-Reranker-v2-m3**

The reranker evaluates the relationship between the user's query and each retrieved document, producing a relevance score.

Current Vector Search workflow:

```text
User Query
    |
    v
Query Embedding
    |
    v
Vector Search (PostgreSQL + pgvector)
    |
    v
Retrieved Documents
    |
    v
BAAI BGE-Reranker-v2-m3
    |
    v
Documents + Relevance Scores
```

At the current development stage, the reranker is integrated only with Vector Search.

The returned documents are not yet sorted by their reranking scores. The score is currently included in the output for each corresponding document.

**Model selection considerations:**

- Local execution without a paid inference API.
- Open-source availability.
- Support for both Russian and English.
- Suitability for multilingual technical documentation.
- Data privacy through local inference.

The model is downloaded from Hugging Face and loaded into GPU memory during application startup. The initial download may take considerable time. Subsequent model initialization takes approximately 3–5 seconds in the current environment.

### 4. Application Lifecycle and Infrastructure

The application uses FastAPI's lifespan mechanism to manage long-lived resources.

The reranker is initialized during application startup rather than being loaded for every incoming request. This avoids repeated model initialization and allows the same model instance to be reused while the application is running.

When the application shuts down, the model object is released so its associated resources can be freed.

**Database connection management**

Database connection management is centralized in a separate module using `psycopg_pool.AsyncConnectionPool`.

The connection pool is created once during application startup and closed during application shutdown.

The pool is configured through environment variables:

- `MIN_CONNECTIONS` — minimum number of connections maintained by the pool.
- `MAX_CONNECTIONS` — maximum number of connections allowed in the pool.

**Ollama client management**

Ollama client creation is separated from the retrieval and document-processing logic. This centralizes client configuration and avoids duplicating client initialization across different modules.

## Design Decisions

### 1. Local-first architecture

Ollama was selected for local LLM and embedding inference.

Reasons:

- No per-token API costs.
- Local execution and data privacy.
- No dependency on external LLM API providers.
- Flexibility to experiment with different models.

The reranker also runs locally, keeping document relevance evaluation within the local infrastructure.

### 2. PostgreSQL + pgvector

PostgreSQL with pgvector is used as the document storage and vector search foundation.

The goal is to keep document content, embeddings, and metadata within one database instead of introducing a separate vector database into the architecture.

PostgreSQL also provides full-text search capabilities, allowing the project to implement keyword-based retrieval alongside vector search.

### 3. Context-aware text splitting

The ingestion pipeline uses LangChain's `MarkdownHeaderTextSplitter` followed by `RecursiveCharacterTextSplitter`.

Markdown headers are preserved as metadata to retain document structure and provide additional context for retrieval and answer generation.

Initial splitting configuration:

- Chunk size: `1200`
- Chunk overlap: `150`

These values are initial configuration choices and may be adjusted based on retrieval quality and evaluation results.

### 4. Document cleaning

Documentation is cleaned before splitting to remove unnecessary elements such as Mermaid diagrams, HTML markup, and other unwanted content.

Cleaning before splitting helps prevent irrelevant content from entering the resulting chunks.

### 5. Document re-ingestion

Before inserting newly processed chunks, existing chunks belonging to the same file are removed.

This prevents duplicate records during re-ingestion and allows updated documentation to replace previously stored content.

### 6. Retrieval and reranking

Vector search and full-text search provide different approaches to finding relevant documentation.

Vector search focuses on semantic similarity, while full-text search identifies textual matches.

A reranking stage is introduced to perform an additional relevance assessment on retrieved documents.

The next architectural step is to combine both retrieval methods into a unified retrieval pipeline and apply reranking to the combined results.

### 7. Resource lifecycle management

Long-lived resources, including the database connection pool and reranker model, are managed through application startup and shutdown procedures.

This avoids repeatedly creating expensive resources and provides a centralized place for their initialization and cleanup.

### 8. Reliability and observability

The project uses asynchronous operations for database interactions and Ollama requests.

Detailed logging and per-file error handling are used to track individual operations, identify failures, and simplify debugging.

Reliability, observability, and correct error handling are prioritized over maximum processing speed.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core development language |
| FastAPI | Backend API |
| Ollama | Local LLM and embedding inference |
| PostgreSQL | Database |
| pgvector | Vector storage and similarity search |
| psycopg | PostgreSQL connectivity |
| psycopg_pool | Asynchronous database connection pooling |
| LangChain | Document splitting and processing |
| BAAI BGE-Reranker-v2-m3 | Document reranking |
| Hugging Face | Reranker model distribution |
| asyncio | Asynchronous execution |

## Current Status

<details>
<summary>Implemented</summary>

- [x] Local Markdown file discovery.
- [x] Document cleaning.
- [x] Markdown header-based splitting.
- [x] Recursive character-based chunking.
- [x] Local embedding generation using Ollama.
- [x] PostgreSQL document storage.
- [x] Document metadata storage.
- [x] Per-file re-ingestion without duplicate chunks.
- [x] Logging and per-file error handling.
- [x] Vector similarity search implementation.
- [x] PostgreSQL full-text search implementation using `websearch_to_tsquery`.
- [x] BAAI BGE-Reranker-v2-m3 integration with Vector Search.
- [x] Reranker initialization and cleanup through FastAPI lifespan.
- [x] Centralized database connection management.
- [x] Asynchronous PostgreSQL connection pooling.
- [x] Centralized Ollama client initialization.
- [x] Environment-based configuration for models, timeouts, and database connections.

</details>

<details>
<summary>Planned</summary>

- [ ] Hybrid Retrieval combining vector and full-text search.
- [ ] Reranking of combined retrieval results.
- [ ] Score-based document sorting and structured retrieval results.
- [ ] Context construction for LLM prompts.
- [ ] RAG-based answer generation.
- [ ] Source-aware answers.
- [ ] Refusal mechanism for insufficient documentation context.
- [ ] LLM-as-a-Judge answer evaluation.
- [ ] Chat history management.
- [ ] Automated retrieval and answer quality evaluation.
- [ ] Improved retrieval quality and performance.

</details>

**Current development stage:** Retrieval and reranking.

Document ingestion, independent retrieval methods, and reranker integration have been implemented. The unified retrieval pipeline and end-to-end RAG answer generation are still under development.

## Configuration

The project uses environment variables for configuration.

Create an `env` file based on `env.example`:

```env
# URL
DATABASE_URL=postgresql://postgres:CHANGE_ME@localhost:5432/postgres
OLLAMA_URL=http://localhost:11434

# MODELS
LLM_MODEL=qwen2.5-coder:7b
LLM_MODEL_EMB=nomic-embed-text

# MODEL TIMEOUTS
TIMEOUT_SECONDS=60.0
TIMEOUT_SECONDS_EMB=10.0

# RERANKER SETTINGS
HF_HUB_OFFLINE=1
TRANSFORMERS_OFFLINE=1

# DATABASE
MIN_CONNECTIONS=1
MAX_CONNECTIONS=10
```

**Configuration overview:**

| Variable | Description |
|---|---|
| `DATABASE_URL` | PostgreSQL connection URL |
| `OLLAMA_URL` | Ollama server address |
| `LLM_MODEL` | LLM used for answer generation |
| `LLM_MODEL_EMB` | Embedding model used for document and query embeddings |
| `TIMEOUT_SECONDS` | Timeout for LLM requests |
| `TIMEOUT_SECONDS_EMB` | Timeout for embedding requests |
| `HF_HUB_OFFLINE` | Hugging Face Hub offline mode |
| `TRANSFORMERS_OFFLINE` | Transformers offline mode |
| `MIN_CONNECTIONS` | Minimum database connection pool size |
| `MAX_CONNECTIONS` | Maximum database connection pool size |

The reranker model is `BAAI/bge-reranker-v2-m3`.

The model weights must be available locally when offline mode is enabled. The initial download requires access to Hugging Face unless the model has already been cached.

## Project Structure

```text
mini-dev-docs/
├── src/
│   ├── core/
│   │   ├── parsing_docs/
│   │   │   ├── clean_docs.py
│   │   │   ├── db_uploader.py
│   │   │   ├── ingest.py
│   │   │   ├── run_ingest.py
│   │   │   └── text_spliter.py
│   │   │
│   │   ├── retriever/
│   │   │   ├── db_search.py
│   │   │   ├── ollama_client.py
│   │   │   └── reranker.py
│   │   │
│   │   └── schema.py
│   │
│   ├── modules/
│   │   ├── databse.py
│   │   ├── exceptions.py
│   │   ├── init_db.py
│   │   └── ollama_config.py
│   │
│   └── main.py
│
├── env.example
├── app.log
└── README.md
```

`app.log` is generated automatically during application execution.

## Development Philosophy

The project follows several engineering principles:

- **Grounded generation:** Answers should be based on retrieved documentation rather than unsupported model knowledge.
- **Honest uncertainty:** The system should not invent information when evidence is insufficient.
- **Local execution:** Prefer locally hosted models and infrastructure.
- **Traceability:** Preserve document metadata to identify the origin of retrieved information.
- **Reliability:** Prioritize correct error handling, logging, and predictable resource management.
- **Modularity:** Separate document processing, retrieval, model clients, database management, and application infrastructure.
- **Evaluation:** Retrieved documents and generated answers should be evaluated rather than blindly trusted.

---

*Mini Dev Docs is an ongoing personal engineering project. Its architecture and implementation will evolve as new components are developed, tested, and evaluated.*