# PageIndex: Page-Level Document Retrieval Without Vector DB

---

## Agenda

1. What is PageIndex?
2. Why PageIndex? (Problem Statement)
3. PageIndex vs Vector DB — When to Use What
4. How PageIndex Works (Architecture)
5. Key Components
6. Live POC Walkthrough
7. Pros, Cons & Trade-offs
8. When to Use PageIndex in Production
9. Q&A

---

## 1. What is PageIndex?

PageIndex is a **page-level document indexing and retrieval** approach where:

- Documents are split into **individual pages** (not arbitrary chunks).
- Each page is indexed as a standalone unit.
- Retrieval is done using **keyword-based ranking** (e.g., BM25) instead of vector embeddings.

> **Key Idea:** Treat each page as a self-contained unit of knowledge and retrieve the most relevant pages for a given query — without needing any vector database.

---

## 2. Why PageIndex? (Problem Statement)

### Challenges with Vector DB-based RAG

| Challenge | Description |
|-----------|-------------|
| **Cost** | Embedding models + hosted vector DB (Pinecone, Weaviate, etc.) add cost |
| **Complexity** | Managing embeddings, vector indexes, and drift over time |
| **Latency** | Embedding generation + ANN search adds latency |
| **Chunking Issues** | Arbitrary chunk sizes can break context across pages |
| **Overkill for Simple Use Cases** | Not every retrieval problem needs semantic search |

### When You Don't Need Vectors

- Documents have **well-structured pages** (PDFs, reports, manuals)
- Queries use **domain-specific keywords** (technical docs, compliance, SOPs)
- You need a **lightweight, fast, and cost-effective** retrieval layer
- You want **zero external dependencies** (no embedding API, no vector DB)

---

## 3. PageIndex vs Vector DB — When to Use What

| Criteria | PageIndex (BM25) | Vector DB (Embeddings) |
|----------|-------------------|----------------------|
| **Search Type** | Keyword / lexical match | Semantic similarity |
| **Infrastructure** | None (in-memory / local) | Vector DB service required |
| **Cost** | Near zero | Embedding API + DB hosting |
| **Latency** | Very low (ms) | Higher (embedding + ANN) |
| **Setup Time** | Minutes | Hours to days |
| **Best For** | Structured docs, keyword-heavy queries | Open-ended, natural language queries |
| **Handles Synonyms** | No (exact token match) | Yes (semantic understanding) |
| **Accuracy on Vague Queries** | Lower | Higher |

### Verdict

> Use **PageIndex** when your documents are structured and queries are keyword-rich.
> Use **Vector DB** when you need semantic understanding of vague or conversational queries.
> Use **both together (hybrid)** for best results in production RAG systems.

---

## 4. How PageIndex Works (Architecture)

```
┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│  Documents   │────▶│  Page Split   │────▶│  Tokenize   │
│ (PDF / Text) │     │ (per page)    │     │ (per page)  │
└─────────────┘     └──────────────┘     └──────┬──────┘
                                                 │
                                                 ▼
                                        ┌────────────────┐
                                        │  BM25 Index    │
                                        │ (in-memory)    │
                                        └───────┬────────┘
                                                │
                    ┌───────────────┐           │
                    │  User Query   │───────────┘
                    └───────┬───────┘
                            │
                            ▼
                    ┌───────────────┐
                    │  Ranked Pages │
                    │ (top-k results│
                    │  with scores) │
                    └───────────────┘
```

### Flow

1. **Load** — Read document and extract text per page
2. **Index** — Tokenize each page and build a BM25 index
3. **Query** — Tokenize the query, score all pages, return top-k

---

## 5. Key Components

### 5.1 Page Loader (`loader.py`)

- Extracts text from each page of a PDF using PyPDF2
- Also supports plain text files with page delimiters
- Each page becomes one entry in the index

### 5.2 PageIndex Engine (`page_index.py`)

- **add_pages(source, pages)** — Indexes pages from a document
- **search(query, top_k)** — Returns top-k pages ranked by BM25 score
- Uses `rank-bm25` library (BM25Okapi variant)

### 5.3 BM25 — How It Ranks

BM25 (Best Matching 25) is a probabilistic ranking function:

```
Score(Q, D) = Σ IDF(qi) * (f(qi, D) * (k1 + 1)) / (f(qi, D) + k1 * (1 - b + b * |D|/avgdl))
```

In simple terms:
- **IDF** — Rare terms get higher weight
- **TF** — More occurrences in a page = higher score
- **Length normalization** — Shorter pages with the same term density score higher

---

## 6. Live POC Walkthrough

### Project Structure

```
pageindex/
├── src/
│   ├── page_index.py    # Core PageIndex engine
│   └── loader.py        # Document loaders (PDF + text)
├── sample_data/
│   └── aws_services.txt # Sample multi-page document
├── demo.py              # Demo script
├── requirements.txt     # Dependencies
└── docs/
    └── session.md       # This document
```

### Running the Demo

```bash
pip install -r requirements.txt
python demo.py
```

### Expected Output

```
Loaded 5 pages from aws_services.txt
Indexed 5 pages

============================================================
Query: serverless compute Lambda
============================================================
  Page 3 | Score: 3.xxxx | AWS Lambda is a serverless compute service...

============================================================
Query: object storage S3 bucket
============================================================
  Page 2 | Score: 2.xxxx | Amazon S3 (Simple Storage Service) is an object storage...

============================================================
Query: generative AI foundation models
============================================================
  Page 5 | Score: 3.xxxx | Amazon Bedrock is a fully managed service that makes foundation models...

============================================================
Query: NoSQL database scalability
============================================================
  Page 4 | Score: 2.xxxx | Amazon DynamoDB is a fully managed NoSQL database service...
```

Each query correctly retrieves the most relevant page based on keyword matching.

---

## 7. Pros, Cons & Trade-offs

### ✅ Pros

- **Zero infrastructure** — No vector DB, no embedding API
- **Fast** — BM25 scoring is sub-millisecond for small-to-medium corpora
- **Transparent** — Easy to debug why a page was ranked high (token overlap)
- **Page-level granularity** — Preserves natural document structure
- **Cost-effective** — No API calls, runs entirely locally

### ❌ Cons

- **No semantic understanding** — "car" won't match "automobile"
- **Keyword dependent** — Queries must use terms present in the document
- **No cross-page context** — Each page is scored independently
- **Scale limits** — BM25 in-memory index doesn't scale to millions of pages

### ⚖️ Trade-offs

| You Get | You Lose |
|---------|----------|
| Simplicity | Semantic matching |
| Speed | Synonym handling |
| Zero cost | Fuzzy/conversational query support |
| Debuggability | Neural ranking quality |

---

## 8. When to Use PageIndex in Production

### Good Fit ✅

- Internal knowledge bases with structured documents (SOPs, runbooks)
- Compliance / regulatory document search (keyword-heavy)
- Technical documentation retrieval
- Quick prototyping before investing in vector DB
- Edge / offline environments with no cloud access

### Not a Good Fit ❌

- Customer-facing chatbots with conversational queries
- Multi-lingual search
- When users ask vague questions ("how do I do that thing?")

### Hybrid Approach (Best of Both Worlds)

```
User Query
    │
    ├──▶ BM25 PageIndex ──▶ Top-K pages (keyword match)
    │
    ├──▶ Vector Search ────▶ Top-K pages (semantic match)
    │
    └──▶ Re-Ranker ────────▶ Final merged results
```

In production RAG systems, combining BM25 + Vector search with a re-ranker (e.g., Cohere Rerank, cross-encoder) gives the best retrieval quality.

---

## 9. Summary

| Aspect | Detail |
|--------|--------|
| **What** | Page-level document indexing using BM25 |
| **Why** | Lightweight, fast, zero-cost alternative to vector DB |
| **When** | Structured docs, keyword queries, prototyping |
| **How** | Split by page → Tokenize → BM25 index → Ranked retrieval |
| **Limitation** | No semantic understanding |
| **Production Tip** | Combine with vector search for hybrid retrieval |

---

## Thank You! Questions?
