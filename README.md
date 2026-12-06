# Mini Dev Docs

**A local RAG-based AI assistant for querying technical documentation.**

Mini Dev Docs is a project focused on building a documentation-grounded AI assistant that provides answers based on technical documentation rather than relying solely on an LLM's pre-trained knowledge.

The main idea is simple: an AI assistant should provide reliable, context-based answers or honestly admit when the available documentation does not contain enough information.

The project is also an opportunity to explore and apply RAG (Retrieval-Augmented Generation), local LLM inference, vector search, and LLM evaluation.

## Problem Statement

LLMs can sometimes provide outdated information, recommend deprecated methods, or confidently generate incorrect solutions.

This is particularly problematic when working with technical documentation, where framework versions, APIs, and recommended approaches change over time.

Mini Dev Docs aims to address this problem by grounding generated answers in a controlled documentation source and introducing an additional answer evaluation stage.

## Project Vision

The planned system will follow this workflow:

1. **Documentation Ingestion** — Load and process local Markdown documentation.
2. **Text Processing** — Clean documents and split them into context-aware chunks.
3. **Embedding Generation** — Convert text chunks into vector representations using a local embedding model.
4. **Vector Storage** — Store document chunks, embeddings, and metadata in PostgreSQL with pgvector.
5. **Retrieval** — Find relevant documentation chunks based on the user's question.
6. **Answer Generation** — Provide the retrieved context to a local LLM through Ollama.
7. **Answer Evaluation** — Use an LLM-as-a-Judge approach to evaluate the generated answer.
8. **Response** — Return the evaluated answer or refuse to answer if the available documentation does not provide sufficient information.

The system is designed around the principle that an unsupported answer is worse than an honest refusal.

## Architecture

### Documentation Ingestion Pipeline

The ingestion pipeline currently follows this sequence:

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

### Design Decisions

**1. Local-first architecture**

Ollama was selected for local LLM and embedding inference.

Reasons:
- No per-token API costs.
- Local execution and data privacy.
- No dependency on external LLM API providers.
- Flexibility to experiment with different models.

**2. PostgreSQL + pgvector**

PostgreSQL with pgvector is used as the document storage and vector search foundation.

The goal is to keep document content, embeddings, and metadata within one database instead of introducing a separate vector database into the architecture.

**3. Context-aware text splitting**

The ingestion pipeline uses LangChain's `MarkdownHeaderTextSplitter` followed by `RecursiveCharacterTextSplitter`.

Markdown headers are preserved as metadata to retain document structure and provide additional context for retrieval and answer generation.

Initial splitting configuration:

- Chunk size: `1200`
- Chunk overlap: `150`

These values are initial configuration choices and may be adjusted based on retrieval quality and evaluation results.

**4. Document cleaning**

Documentation is cleaned before splitting to remove unnecessary elements such as Mermaid diagrams, HTML markup, and other unwanted content.

Cleaning before splitting helps prevent irrelevant content from entering the resulting chunks.

**5. Idempotent document ingestion**

Before inserting newly processed chunks, existing chunks belonging to the same file are removed.

This prevents duplicate records during re-ingestion and allows updated documentation to replace previously stored content.

**6. Asynchronous processing**

Async operations are used for database interactions and Ollama requests.

The ingestion process also uses detailed logging to track individual files, identify failures, and make debugging easier.

Reliability, observability, and correct error handling are prioritized over maximum processing speed.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core development language |
| FastAPI | Backend API |
| Ollama | Local LLM and embedding inference |
| PostgreSQL | Database |
| pgvector | Vector storage and similarity search |
| LangChain | Document splitting and processing |
| psycopg | Asynchronous PostgreSQL connectivity |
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
- [x] Keyword search implementation.


</details>

<details>
<summary>Planned</summary>

- [ ] Integration of retrieval methods into the RAG pipeline.
- [ ] Context construction for LLM prompts.
- [ ] RAG-based answer generation.
- [ ] Source-aware answers.
- [ ] Refusal mechanism for insufficient documentation context.
- [ ] LLM-as-a-Judge answer evaluation.
- [ ] Chat history management.
- [ ] Improved evaluation and retrieval quality.

</details>

**Current development stage:** Documentation ingestion.

The retrieval and answer generation pipeline is not yet implemented.

## Configuration

The project uses environment variables for configuration.

Create a `.env` file based on `.env.example`:

```env
DATABASE_URL=postgresql://postgres:CHANGE_ME@localhost:5432/postgres
OLLAMA_URL=http://localhost:11434
LLM_MODEL=qwen2.5-coder:7b
TIMEOUT_SECONDS=90.0
```

The embedding model currently used by the ingestion pipeline is `nomic-embed-text`.

## Project Structure

```text
mini-dev-docs/
├── src/
│   ├── core/
│   │   ├── parsing_docs/
│   │   │   ├── clean_docs.py
│   │   │   ├── ingest.py
│   │   │   ├── text_spliter.py
│   │   │   └── run_ingest.py
│   │   ├── database.py
│   │   └── schema.py
│   ├── modules/
│   │   ├── init_db.py
│   │   └── ollama.py
│   └── main.py
├── .env.example
├── .gitignore
└── README.md
```

## Development Philosophy

The project follows several principles:

- **Grounded generation:** Answers should be based on retrieved documentation.
- **Honest uncertainty:** The system should not invent information when evidence is insufficient.
- **Local execution:** Prefer local models and infrastructure.
- **Traceability:** Preserve document metadata to understand where retrieved information originated.
- **Reliability:** Prioritize error handling, logging, and predictable processing.
- **Evaluation:** Generated answers should be evaluated rather than blindly trusted.

---

*Mini Dev Docs is an ongoing personal engineering project. Its architecture and implementation will evolve as new components are developed and evaluated.*