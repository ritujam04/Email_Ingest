# SenAI CRM Intelligence Platform - Setup Guide

This guide will help you get the complete SenAI platform up and running.

## Prerequisites

- Python 3.11+
- Node.js 20+
- PostgreSQL 15+ with pgvector extension
- Redis 7+
- Anthropic API key

## Quick Start (Docker - Recommended)

### 1. Set Up Environment Variables

Create `.env` file in the `backend` directory:

```bash
cd backend
cp ../.env.example .env
```

Edit `.env` and add your Anthropic API key:
```
ANTHROPIC_API_KEY=sk-ant-your-key-here
```

### 2. Start Services with Docker Compose

```bash
# From project root
docker-compose up -d
```

This starts:
- PostgreSQL with pgvector
- Redis
- Backend API (port 8000)
- Frontend (port 3000)
- Celery worker (background jobs)

### 3. Set Up Database

```bash
# Install Python dependencies
cd backend
pip install -r ../requirements.txt

# Create database tables
python -c "from db.models import Base; from sqlalchemy import create_engine; engine = create_engine('postgresql://postgres:password@localhost:5432/senai_crm'); Base.metadata.create_all(engine)"

# Seed knowledge base
python db/seed_kb.py --kb-dir ../knowledge_base/
```

Expected output:
```
[pricing_policy.md]    → 8 chunks embedded ✓
[sla_policy.md]        → 6 chunks embedded ✓
[refund_policy.md]     → 7 chunks embedded ✓
[api_docs.md]          → 9 chunks embedded ✓
[compliance_faq.md]    → 6 chunks embedded ✓
[escalation_matrix.md] → 5 chunks embedded ✓
Total: 41 chunks in vector store
```

### 4. Run Email Simulation

```bash
# Ingest the 60 emails from the dataset
cd backend/scripts
python simulate.py --file ../../email-data-advanced.json --speed 1
```

This will:
- Send all 60 emails to the API
- Process them through the full pipeline
- Show real-time progress

### 5. Access the Application

- **Frontend Dashboard**: http://localhost:3000
- **API Documentation**: http://localhost:8000/docs
- **Backend API**: http://localhost:8000

## Manual Setup (Without Docker)

### 1. Database Setup

```bash
# Create database
psql -U postgres -c "CREATE DATABASE senai_crm;"

# Enable pgvector extension
psql -U postgres -d senai_crm -c "CREATE EXTENSION vector;"
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv .venv

# Activate (Windows)
.venv\Scripts\activate

# Install dependencies
pip install -r ../requirements.txt

# Set up environment
cp ../.env.example .env
# Edit .env with your configuration

# Create database tables and seed KB
python db/seed_kb.py --kb-dir ../knowledge_base/

# Start backend
uvicorn main:app --reload --port 8000
```

### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

### 4. Redis (for Celery)

```bash
# Start Redis (if not using Docker)
redis-server
```

### 5. Celery Worker (Optional - for async processing)

```bash
cd backend
celery -A tasks.agent_runner worker --loglevel=info
```

## Testing the System

### 1. Check API Health

```bash
curl http://localhost:8000/
```

Expected response:
```json
{
  "service": "SenAI CRM Intelligence Platform",
  "version": "1.0.0",
  "status": "operational"
}
```

### 2. Test RAG Search

```bash
curl "http://localhost:8000/rag/search?q=non-profit+discount"
```

Should return relevant KB chunks about pricing.

### 3. Run Email Simulation

```bash
cd backend/scripts

# Full simulation (1 email/sec)
python simulate.py --file ../../email-data-advanced.json --speed 1

# Fast load test (10 emails/sec)
python simulate.py --file ../../email-data-advanced.json --speed 10

# Single thread test
python simulate.py --thread thread_bob_outage
```

### 4. Check Dashboard

Open http://localhost:3000 and verify:
- Total emails count increases
- Status distribution updates
- Emails appear in inbox

### 5. Inspect Email Details

1. Go to Inbox tab
2. Click on any email
3. Check tabs:
   - **Email**: Full content and draft reply
   - **Classification**: Category, urgency, sentiment
   - **Agent**: ReAct reasoning steps
   - **RAG**: Retrieved knowledge base chunks

## Architecture Components

### Backend (FastAPI)
- **Port**: 8000
- **Location**: `backend/main.py`
- **Features**: Email ingestion, AI classification, agent workflows

### Frontend (React + Vite)
- **Port**: 3000
- **Location**: `frontend/src/`
- **Views**: Dashboard, Inbox, Email Detail, Thread View

### Database (PostgreSQL + pgvector)
- **Port**: 5432
- **Tables**: emails, contacts, threads, knowledge_base, drafts, audit_log
- **Vector search**: HNSW index on embeddings

### Cache (Redis)
- **Port**: 6379
- **Usage**: Web intelligence caching, Celery broker

## Key Features to Explore

### 1. Multi-Layer Intelligence
- **Layer 1**: Heuristic pre-filter (spam, security, urgency)
- **Layer 2**: LLM classification with Claude
- **Layer 3**: Sentiment tracking and churn risk

### 2. RAG Pipeline
- 41 knowledge base chunks from 6 policy documents
- Cosine similarity search with pgvector
- Top-3 retrieval for context

### 3. Autonomous Agent
- ReAct pattern (Reason + Act)
- 6 reasoning steps max
- Auto-reply validation rules

### 4. Special Scenarios
- GDPR requests → auto-flag for legal
- Ransomware → immediate security escalation
- Churn risk → retention workflow
- Enterprise accounts → human review required

## Troubleshooting

### Database Connection Error
```bash
# Check PostgreSQL is running
pg_isready -h localhost -p 5432

# Check connection string in .env
DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/senai_crm
```

### pgvector Extension Missing
```bash
psql -U postgres -d senai_crm -c "CREATE EXTENSION vector;"
```

### Frontend Not Loading
```bash
# Check if backend is running
curl http://localhost:8000/

# Check frontend proxy in vite.config.js
# Should proxy /api to http://localhost:8000
```

### Anthropic API Error
```bash
# Verify API key in .env
echo $ANTHROPIC_API_KEY

# Test API key
curl https://api.anthropic.com/v1/messages \
  -H "x-api-key: $ANTHROPIC_API_KEY" \
  -H "anthropic-version: 2023-06-01" \
  -H "content-type: application/json" \
  -d '{"model":"claude-sonnet-4-20250514","max_tokens":10,"messages":[{"role":"user","content":"Hi"}]}'
```

### Embedding Model Download
The first time you run the system, it will download the sentence-transformers model (~80MB). This is normal and happens once.

## Performance Notes

- **Email processing**: ~2-3 seconds per email (includes LLM calls)
- **RAG retrieval**: <50ms for top-3 chunks
- **Concurrent load**: System handles 10 emails/sec comfortably
- **Database size**: 60 emails + 41 KB chunks ≈ 5MB

## Next Steps

1. **Explore the Dashboard**: View real-time statistics
2. **Check Email Details**: See AI classification and agent reasoning
3. **Test Special Cases**: Look for GDPR, security, or churn scenarios
4. **Review Thread Conversations**: See multi-email interactions
5. **Inspect RAG Context**: Verify knowledge base retrieval accuracy

## Support

For questions or issues, refer to the main README.md or the technical documentation in the project.
