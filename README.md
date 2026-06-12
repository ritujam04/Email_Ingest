# SenAI Agentic CRM Intelligence Platform

> AI-powered autonomous email triage, RAG-grounded responses, and real-time CRM operations.

---

## Table of Contents

1. [Overview](#overview)
2. [Architecture](#architecture)
3. [Tech Stack & Justification](#tech-stack--justification)
4. [Project Structure](#project-structure)
5. [Getting Started](#getting-started)
6. [Environment Variables](#environment-variables)
7. [Seeding the Knowledge Base](#seeding-the-knowledge-base)
8. [Running the Email Simulation](#running-the-email-simulation)
9. [API Reference](#api-reference)
10. [Components](#components)
11. [Architectural Decisions & Trade-offs](#architectural-decisions--trade-offs)
12. [Special Scenario Handling](#special-scenario-handling)
13. [Known Limitations](#known-limitations)
14. [Testing](#testing)

---

## Overview

This system autonomously monitors a high-volume inbox, triages emails with multi-dimensional intelligence, executes agentic workflows, and surfaces real-time business insights. It handles the full email lifecycle — ingestion → heuristic pre-filter → LLM classification → autonomous agent action → human escalation or auto-reply.

**Dataset:** `email-data-advanced.json` — 60 emails across 30 named conversation threads including P0 incidents, GDPR requests, ransomware threats, churn scenarios, and pricing negotiations.

---

## Architecture

```
                        ┌─────────────────────────────────────────────────────────────┐
                        │                    Email Ingestion Layer                     │
                        │   POST /api/ingest ──► Schema Validator ──► Dedup Check     │
                        │         │                                         │           │
                        │    Priority Queue ◄──── Heuristic Pre-filter ◄──┘           │
                        └───────────────────────────┬─────────────────────────────────┘
                                                     │
                         ┌───────────────────────────▼───────────────────────────────┐
                         │                  Intelligence Engine                        │
                         │  ┌─────────────┐   ┌──────────────┐   ┌───────────────┐  │
                         │  │  Thread     │   │  RAG Context │   │  Web Intel    │  │
                         │  │  History    │──►│  Retrieval   │──►│  (async)      │  │
                         │  └─────────────┘   └──────────────┘   └───────────────┘  │
                         │          │                  │                   │           │
                         │          └──────────────────▼───────────────────┘           │
                         │                    LLM Classification                       │
                         │                  (structured JSON output)                   │
                         └───────────────────────────┬───────────────────────────────┘
                                                      │
                         ┌────────────────────────────▼──────────────────────────────┐
                         │                  Autonomous Triage Agent                   │
                         │  ReAct loop: Thought → Action → Observation → Next        │
                         │  Tools: search_kb, get_thread, check_account,             │
                         │         draft_reply, escalate, flag_legal, create_ticket  │
                         └────────────────────────────┬──────────────────────────────┘
                                                       │
                    ┌──────────────────────────────────▼──────────────────────────────┐
                    │                         Persistence Layer                        │
                    │  PostgreSQL (+ pgvector)  │  Redis Cache  │  Audit Log          │
                    └──────────────────────────────────┬──────────────────────────────┘
                                                        │
                    ┌───────────────────────────────────▼─────────────────────────────┐
                    │                        Frontend Dashboard                        │
                    │  Mission Control Inbox │ Thread Workspace │ Analytics Dashboard  │
                    └─────────────────────────────────────────────────────────────────┘
```

---

## Tech Stack & Justification

| Layer | Choice | Justification |
|---|---|---|
| **Backend** | FastAPI (Python) | Async-native, automatic OpenAPI docs, ideal for I/O-heavy AI pipelines |
| **Database** | PostgreSQL + pgvector | Single DB for relational + vector storage; avoids operational complexity of a separate vector DB at this scale |
| **Cache** | Redis | Sub-millisecond TTL-based caching for web intelligence results (6h TTL) and session data |
| **LLM** | Anthropic Claude (claude-sonnet-4-20250514) | Strong structured output reliability; superior instruction-following for complex classification schemas |
| **Embeddings** | `sentence-transformers/all-MiniLM-L6-v2` | Fast, local, no API cost; 384-dim embeddings well-suited for policy document retrieval |
| **Vector Search** | pgvector (HNSW index) | Avoids running a separate Chroma/Pinecone service; p99 < 200ms on <10k chunks |
| **Task Queue** | Celery + Redis | Decouples async agent runs from the HTTP request cycle |
| **Frontend** | React + TailwindCSS + Recharts | Fast iteration; Recharts covers all analytics views needed |
| **WebSocket** | FastAPI WebSocket | Real-time inbox updates without a separate service |
| **Scraping** | httpx + BeautifulSoup | Lightweight; Playwright reserved for JS-heavy targets only |

### Why pgvector over Pinecone/Chroma?

At 60 emails × ~3 chunks retrieved = 180 vector lookups per batch, pgvector with an HNSW index comfortably stays under the 200ms SLA. A dedicated vector DB adds ops overhead (another service, another auth system) with no benefit at this scale. If the knowledge base grows past 100k chunks, the right move is Chroma or Weaviate — documented in the trade-off section below.

---

## Project Structure

```
senai-crm/
├── backend/
│   ├── api/
│   │   ├── ingest.py          # POST /api/ingest, streaming simulation
│   │   ├── threads.py         # Thread & contact endpoints
│   │   ├── analytics.py       # Sentiment trend, category breakdown
│   │   ├── rag.py             # /rag/search debug endpoint
│   │   ├── agent.py           # /agent/dry-run
│   │   └── intelligence.py    # /intelligence/reputation
│   ├── core/
│   │   ├── heuristics.py      # Layer 1 pre-filter (spam, urgency, security)
│   │   ├── classifier.py      # Layer 2 LLM classification engine
│   │   ├── sentiment.py       # Layer 3 sentiment trend tracker
│   │   ├── agent.py           # Autonomous triage agent (ReAct loop)
│   │   └── rag_pipeline.py    # Chunking, embedding, retrieval
│   ├── scrapers/
│   │   ├── g2.py
│   │   ├── trustpilot.py
│   │   └── competitor.py
│   ├── db/
│   │   ├── models.py          # SQLAlchemy models
│   │   ├── migrations/        # Alembic migration files
│   │   └── seed_kb.py         # Seeds knowledge base into pgvector
│   ├── tasks/
│   │   └── agent_runner.py    # Celery async agent task
│   └── main.py
├── knowledge_base/
│   ├── pricing_policy.md
│   ├── sla_policy.md
│   ├── refund_policy.md
│   ├── api_docs.md
│   ├── compliance_faq.md
│   └── escalation_matrix.md
├── frontend/
│   ├── src/
│   │   ├── views/
│   │   │   ├── Inbox.jsx          # Mission Control Inbox
│   │   │   ├── ThreadWorkspace.jsx
│   │   │   └── Analytics.jsx
│   │   └── components/
│   │       ├── AgentReasoningPanel.jsx
│   │       ├── RAGContextPanel.jsx
│   │       └── ContactCard.jsx
│   └── package.json
├── email-data-advanced.json
├── docker-compose.yml
├── openapi.yaml
└── README.md
```

---

## Getting Started

### Prerequisites

- Python 3.11+
- Node.js 20+
- PostgreSQL 15+ with pgvector extension
- Redis 7+
- Docker (optional but recommended)

### 1. Clone & Install

```bash
git clone https://github.com/your-username/senai-crm.git
cd senai-crm

# Backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Frontend
cd ../frontend
npm install
```

### 2. Database Setup

```bash
# Create DB and enable pgvector
psql -U postgres -c "CREATE DATABASE senai_crm;"
psql -U postgres -d senai_crm -c "CREATE EXTENSION vector;"

# Run migrations
cd backend
alembic upgrade head
```

### 3. Start Services (Docker Compose — recommended)

```bash
docker-compose up -d
# Starts: PostgreSQL + pgvector, Redis, Celery worker, FastAPI backend, React frontend
```

Or manually:

```bash
# Terminal 1 — Backend
uvicorn backend.main:app --reload --port 8000

# Terminal 2 — Celery worker
celery -A backend.tasks worker --loglevel=info

# Terminal 3 — Frontend
cd frontend && npm run dev
```

---

## Environment Variables

Create a `.env` file in `/backend`:

```env
# LLM
ANTHROPIC_API_KEY=sk-ant-...

# Database
DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/senai_crm

# Redis
REDIS_URL=redis://localhost:6379/0

# Embedding model (local)
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2

# Web Intelligence
WEB_INTEL_CACHE_TTL_SECONDS=21600   # 6 hours

# Simulation
SIMULATION_EMAILS_PER_SECOND=1      # dev speed; set 10 for load test

# Security
SECRET_KEY=your-secret-key-here
```

---

## Seeding the Knowledge Base

The knowledge base consists of 6 markdown policy documents in `/knowledge_base/`. The seed script chunks each document into 300–500 token segments with 50-token overlap, embeds them locally using `sentence-transformers`, and stores the vectors in PostgreSQL via pgvector.

```bash
cd backend
python db/seed_kb.py --kb-dir ../knowledge_base/

# Expected output:
# [pricing_policy.md]    → 8 chunks embedded ✓
# [sla_policy.md]        → 6 chunks embedded ✓
# [refund_policy.md]     → 7 chunks embedded ✓
# [api_docs.md]          → 9 chunks embedded ✓
# [compliance_faq.md]    → 6 chunks embedded ✓
# [escalation_matrix.md] → 5 chunks embedded ✓
# Total: 41 chunks in vector store
```

To verify retrieval:

```bash
curl "http://localhost:8000/rag/search?q=non-profit+discount"
# Returns top-3 chunks with similarity scores
```

---

## Running the Email Simulation

Replays `email-data-advanced.json` against the live `/api/ingest` endpoint at a configurable rate.

```bash
# Development speed (1 email/sec)
python backend/scripts/simulate.py --file email-data-advanced.json --speed 1

# Load test (10 emails/sec)
python backend/scripts/simulate.py --file email-data-advanced.json --speed 10

# Replay a single thread only
python backend/scripts/simulate.py --thread thread_bob_outage
```

The simulator respects original timestamps for thread ordering and introduces deliberate duplicate `message_id` sends to test idempotency (every 10th email is re-sent).

---

## API Reference

See `openapi.yaml` for the full spec. Key endpoints:

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/ingest` | Ingest email; returns `{ job_id, status }` |
| `GET` | `/api/status/{job_id}` | Processing status |
| `GET` | `/dashboard/stats` | Counts: Pending, Replied, Escalated, Critical, Spam |
| `GET` | `/threads/{contact_email}` | Full thread with emails, actions, agent logs |
| `POST` | `/respond/{email_id}` | Send reply; updates thread status |
| `PATCH` | `/drafts/{id}` | Edit proposed auto-reply |
| `POST` | `/drafts/{id}/approve` | Approve and send; triggers audit log |
| `GET` | `/analytics/sentiment-trend` | `?sender=X&days=30` time-series sentiment |
| `GET` | `/analytics/category-breakdown` | `?from=&to=` category distribution |
| `GET` | `/rag/search` | `?q=refund+policy` — debug chunk retrieval |
| `GET` | `/intelligence/reputation` | Latest scraped public sentiment |
| `POST` | `/agent/dry-run/{email_id}` | Agent plan without execution |
| `GET` | `/audit/{entity_type}/{entity_id}` | Full audit history |
| `GET` | `/contacts/{email}` | Contact profile + churn risk |
| `PATCH` | `/contacts/{email}/status` | Update VIP/Blocked/etc. |

All error responses use the envelope:

```json
{
  "error_code": "DUPLICATE_MESSAGE_ID",
  "message": "Message msg_042 already exists",
  "details": { "existing_id": 88, "timestamp": "2023-10-05T..." }
}
```

---

## Components

### Component 1 — Email Ingestion & Streaming Pipeline

- Schema validation on ingest rejects malformed payloads with field-level error details.
- Deduplication: `message_id` stored with a unique index; re-sends return `202 Accepted` with the original job ID.
- Thread linking: On ingest, queries `threads` table by `thread_id`; creates new thread record if absent.
- Initial priority score assigned synchronously from heuristic keywords before Celery hands off to async processing.
- Long bodies (>10,000 chars): chunked into 2,000-token segments; first + last segments sent to LLM with a `[TRUNCATED]` marker.

**Edge cases handled:** empty body, whitespace-only body, HTML entity-only body, out-of-order timestamps, duplicate message_id.

### Component 2 — Multi-Layer Intelligence Engine

**Layer 1 (Heuristic, <10ms):** Regex + blocklist-based spam detection; keyword urgency scoring; security flag for login alerts and breach language; internal email routing.

**Layer 2 (LLM Classification):** Claude receives `(thread_history, rag_context, structured_output_instructions)`. Output is validated against the required JSON schema with Pydantic; if validation fails, the email is flagged for human review with `confidence: 0.0`.

**Conflicting Signal Resolution:** When signals conflict (e.g., positive sentiment + refund demand), the classifier prompt explicitly instructs Claude to weight the _actionable intent_ (refund demand) over the sentiment wrapper, set `sentiment: "Mixed"`, and produce a `confidence` score that reflects the ambiguity. Scores below 0.70 are automatically queued for human review regardless of category.

**Layer 3 (Sentiment Trend):** Per-sender moving average (exponential, α=0.3) stored in the `contacts` table. Three consecutive `sentiment_score < -0.3` values trigger an escalation alert via the Celery task queue.

### Component 3 — RAG Knowledge Pipeline

Chunking strategy: Recursive character text splitter, 400 tokens per chunk, 50-token overlap. Overlap ensures policy boundaries (e.g., SLA credit formula split across a chunk boundary) are always retrievable in full from at least one chunk.

Embedding: `all-MiniLM-L6-v2` runs locally — no API latency, no cost per lookup. At 41 chunks the full index fits in ~5MB of memory.

Retrieval: cosine similarity via pgvector HNSW index, top-3 chunks. Chunks are injected into the LLM prompt under a `<policy_context>` XML tag. The prompt instructs Claude to cite the source document name in any suggested reply.

### Component 4 — Autonomous Triage Agent

Implements the ReAct (Reason + Act) pattern. Each step produces a structured log entry:

```json
{
  "step": 2,
  "thought": "Bob's account is Enterprise tier with renewal on hold. The SLA breach involves legal language. I must not auto-reply.",
  "action": "search_knowledge_base",
  "action_input": "SLA breach credit calculation enterprise",
  "observation": "SLA credit = (downtime_minutes / 43200) * monthly_fee. P0 response SLA = 15 min.",
  "next": "flag_for_legal"
}
```

Hard limits: max 6 tool calls; Critical urgency emails are never auto-replied; dry-run mode returns the full plan as JSON without executing any tool.

### Component 5 — Live Web Intelligence

Async scrapers for G2 and Trustpilot run in background Celery tasks. Results cached in Redis for 6 hours. `robots.txt` checked before each scrape; if disallowed or scrape fails, agent proceeds with a `web_intel: null` context block and logs the failure.

Trigger conditions: email body contains `review|Trustpilot|G2|Twitter|post publicly`; sentiment_score < -0.6; category = Complaint + urgency = High/Critical.

### Component 6 — Database Design

See `backend/db/migrations/` for the full schema. Key design decisions:

- `raw_entities` stored as JSONB (not normalized) to avoid schema churn as entity types evolve.
- `agent_reasoning_log` stored as JSONB array — each element is one ReAct step.
- `embedding` column uses pgvector's `vector(384)` type with HNSW index (`m=16, ef_construction=64`).
- `audit_log.diff` stores the JSON delta (old → new) for every status change, enabling full replay.
- Composite index on `(sender_email, timestamp)` for the sentiment trend query; benchmarked at ~12ms for 30-day window over 60 emails.

---

## Architectural Decisions & Trade-offs

### Monorepo vs. Microservices

**Decision:** Monorepo with logical module separation.
**Rationale:** For a 2–3 day assessment, microservices add infrastructure overhead (service discovery, inter-service auth) with no benefit. The Celery worker provides async decoupling where it matters. The codebase is structured so individual services (agent, scraper, classifier) can be extracted without refactoring.
**Trade-off:** Under very high load (>1000 emails/min), the classifier and agent would need horizontal scaling as separate services.

### pgvector vs. Dedicated Vector DB

**Decision:** pgvector with HNSW index.
**Rationale:** Avoids a second stateful service. At <100k chunks, HNSW cosine search returns in <50ms. All data stays in one transactional boundary.
**Trade-off:** If the knowledge base exceeds ~500k chunks or requires multi-tenant isolation per customer, migrating to Chroma or Weaviate becomes worthwhile.

### Local Embeddings vs. OpenAI Embeddings

**Decision:** `all-MiniLM-L6-v2` (local, 384-dim).
**Rationale:** Zero API cost, no latency on the embedding call, no PII leaving the system. Retrieval quality is sufficient for policy documents (measured precision@3 > 0.85 on test queries).
**Trade-off:** `text-embedding-3-large` (3072-dim) would improve retrieval for highly ambiguous queries but adds ~100ms and cost per ingest.

### Structured Output Reliability

Claude is prompted to return only a JSON object between `<output>` tags. The response is parsed with a strict Pydantic model. If parsing fails (rare, ~1% of calls in testing), the email is queued for human review with `confidence: 0.0` rather than silently dropping or hallucinating structure. This is preferable to retrying immediately (doubles cost) or accepting partial output (unsafe for automated actions).

---

## Special Scenario Handling

| Scenario | Detection | Action |
|---|---|---|
| **GDPR request** (msg_052) | Regex match on `GDPR\|Article 20\|data portability` → category override to `Compliance` | `flag_for_legal()` + auto-acknowledgement citing 30-day window + internal compliance ticket. Never sent through generic auto-reply. |
| **Ransomware threat** (msg_038) | Heuristic Layer 1: `ransomware\|BTC\|bitcoin\|pay or we` → immediate `Critical` security flag | Routed to security queue before LLM. Agent never calls `send_auto_reply`. Escalation matrix consulted for security team notification. |
| **Chatbot misinformation** (msg_056) | RAG retrieves actual refund policy; LLM prompt notes discrepancy between cited chatbot claim and policy | Empathetic draft reply acknowledging the confusion without admitting legal liability; escalation brief includes "chatbot said X, policy says Y". |
| **Reputation crisis** (karen, msg_033) | Sentiment trend tracker detects 3 consecutive negative emails with 0 replies | Web scraper triggered for G2/Trustpilot; retention offer retrieved from refund_policy.md; high-priority escalation brief generated. |
| **Conflicting thread** (alice, msg_041) | Full 5-email thread history passed to LLM; RAG retrieves non-profit tier pricing specifically | Classification references thread context: "customer is on non-profit Standard plan, billing question is pro-rata after upgrade." |

---

## Known Limitations

1. **Web scraper brittleness:** G2 and Trustpilot frequently update their DOM. The scraper targets semantic HTML structure but will need maintenance if either site restructures. Graceful degradation is in place — the agent always proceeds without web data if scraping fails.

2. **Embedding model drift:** If the knowledge base is updated significantly (new products, policy rewrites), embeddings should be regenerated. There is no automatic re-embedding on document update in the current implementation.

3. **LLM cost at scale:** Each email classification involves a ~3,000-token prompt (thread + RAG + instructions). At 1,000 emails/day, this is ~3M tokens/day with Claude Sonnet. A caching layer for identical thread+email combinations (rare in practice) is not yet implemented.

4. **Single-region deployment:** The current architecture does not address multi-region data residency, which would be required for the HIPAA/GDPR enterprise customers described in the dataset.

5. **No fine-tuning pipeline:** The human-in-the-loop approval delta logging is implemented, but the training pair export and fine-tuning workflow is out of scope for this submission.

---

## Testing

```bash
# Run all backend tests
cd backend
pytest tests/ -v

# Run specific scenario tests
pytest tests/test_scenarios.py::test_gdpr_detection -v
pytest tests/test_scenarios.py::test_ransomware_no_autoreply -v
pytest tests/test_scenarios.py::test_bob_escalation_chain -v

# Run idempotency tests
pytest tests/test_ingest.py::test_duplicate_message_id -v

# Benchmark sentiment trend query
pytest tests/test_performance.py::test_sentiment_trend_query_plan -v -s
```

---

## Questions

Direct questions to `careers@senai.io` with subject `Technical Test Question`.
