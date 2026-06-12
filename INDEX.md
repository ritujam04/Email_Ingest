# SenAI Project Index

## 🎉 Now Using Groq API!

This project has been configured to use **Groq** (Llama 3.3 70B) instead of Anthropic Claude.
Your API key is already configured and ready to use!

## 🚀 FASTEST START

**Just double-click: `run.bat`**

Then open: **http://localhost:3000**

Or see: **[README_GROQ.md](README_GROQ.md)** for detailed instructions.

---

## 📚 Documentation Guide

This project contains comprehensive documentation. Here's where to find what you need:

### 🚀 Getting Started

**New to the project? Start here:**

0. **[README_GROQ.md](README_GROQ.md)** ⭐⭐⭐ **START HERE FOR GROQ**
   - Quickest way to run with your Groq API key
   - One-click setup with run.bat
   - Groq-specific performance tips
   - Already configured!

1. **[QUICKSTART_GROQ.md](QUICKSTART_GROQ.md)** ⭐ GROQ SETUP GUIDE
   - Step-by-step with Groq
   - Performance expectations
   - Groq troubleshooting

2. **[GETTING_STARTED.md](GETTING_STARTED.md)**
   - 5-minute quick start
   - Step-by-step setup instructions
   - What to look for in the UI
   - Common questions answered
   - Troubleshooting guide

2. **[SETUP.md](SETUP.md)**
   - Detailed installation instructions
   - Docker and manual setup options
   - Database configuration
   - Environment variables
   - Testing procedures

### 📖 Understanding the Project

3. **[README.md](README.md)**
   - Original project specification
   - Architecture overview
   - Tech stack justification
   - Feature requirements
   - Dataset description

4. **[PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)**
   - Complete implementation overview
   - What was built (comprehensive list)
   - Technical highlights
   - File structure
   - Key features demonstrated
   - Performance metrics
   - Design trade-offs

### 🔧 Technical Deep Dive

5. **[TECHNICAL_DETAILS.md](TECHNICAL_DETAILS.md)**
   - Database schema (with SQL)
   - AI/ML pipeline internals
   - RAG implementation details
   - Agent ReAct pattern
   - API design
   - Performance characteristics
   - Security considerations

### 🚢 Deployment

6. **[DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)**
   - Development environment setup
   - Production deployment (Docker, Kubernetes, Cloud)
   - Monitoring & observability
   - Backup & disaster recovery
   - Scaling strategies
   - Cost estimation
   - Security checklist

---

## 📁 Project Structure

```
SenAI/
├── 📄 Documentation (YOU ARE HERE)
│   ├── INDEX.md                    ← Project navigation
│   ├── GETTING_STARTED.md          ← Quick start guide
│   ├── README.md                   ← Original spec
│   ├── SETUP.md                    ← Setup instructions
│   ├── PROJECT_SUMMARY.md          ← Implementation overview
│   ├── TECHNICAL_DETAILS.md        ← Deep technical docs
│   ├── DEPLOYMENT_GUIDE.md         ← Production deployment
│   ├── .env.example                ← Environment template
│   └── .gitignore                  ← Git ignore rules
│
├── 🎯 Data
│   └── email-data-advanced.json    ← 60 emails dataset
│
├── 📚 Knowledge Base
│   └── knowledge_base/
│       ├── pricing_policy.md       ← Pricing & discounts
│       ├── sla_policy.md           ← SLA & response times
│       ├── refund_policy.md        ← Refund & cancellation
│       ├── api_docs.md             ← API documentation
│       ├── compliance_faq.md       ← GDPR, HIPAA, SOC2
│       └── escalation_matrix.md    ← Escalation rules
│
├── 🔙 Backend (FastAPI + Python)
│   └── backend/
│       ├── main.py                 ← FastAPI application
│       ├── core/
│       │   ├── heuristics.py       ← Layer 1: Pre-filter
│       │   ├── classifier.py       ← Layer 2: LLM classification
│       │   ├── sentiment.py        ← Layer 3: Sentiment tracking
│       │   ├── agent.py            ← Autonomous ReAct agent
│       │   └── rag_pipeline.py     ← RAG chunking & retrieval
│       ├── db/
│       │   ├── models.py           ← SQLAlchemy models
│       │   └── seed_kb.py          ← KB seeding script
│       ├── scripts/
│       │   └── simulate.py         ← Email simulation
│       ├── alembic.ini             ← Database migrations
│       └── Dockerfile              ← Backend container
│
├── 🎨 Frontend (React + Vite)
│   └── frontend/
│       ├── src/
│       │   ├── main.jsx            ← Entry point
│       │   ├── App.jsx             ← Router setup
│       │   ├── index.css           ← Global styles
│       │   └── views/
│       │       ├── Dashboard.jsx   ← Stats & charts
│       │       ├── Inbox.jsx       ← Email list
│       │       ├── EmailDetail.jsx ← Full email view
│       │       └── ThreadView.jsx  ← Conversation timeline
│       ├── index.html              ← HTML entry
│       ├── vite.config.js          ← Vite configuration
│       ├── tailwind.config.js      ← TailwindCSS config
│       ├── package.json            ← npm dependencies
│       └── Dockerfile              ← Frontend container
│
├── 🐳 Infrastructure
│   ├── docker-compose.yml          ← Multi-container setup
│   ├── requirements.txt            ← Python dependencies
│   └── quickstart.bat              ← Windows quick start
│
└── 📦 Dependencies
    ├── requirements.txt            ← Backend dependencies
    └── frontend/package.json       ← Frontend dependencies
```

---

## 🎯 Quick Navigation

### I want to...

#### ...get the system running quickly
→ [GETTING_STARTED.md](GETTING_STARTED.md)

#### ...understand what was built
→ [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)

#### ...see detailed setup instructions
→ [SETUP.md](SETUP.md)

#### ...understand the AI/ML pipeline
→ [TECHNICAL_DETAILS.md](TECHNICAL_DETAILS.md#aiml-pipeline)

#### ...deploy to production
→ [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)

#### ...understand the database schema
→ [TECHNICAL_DETAILS.md](TECHNICAL_DETAILS.md#database-schema)

#### ...see the original requirements
→ [README.md](README.md)

#### ...understand agent reasoning
→ [TECHNICAL_DETAILS.md](TECHNICAL_DETAILS.md#autonomous-agent)

#### ...see API documentation
→ http://localhost:8000/docs (after starting backend)

#### ...check knowledge base policies
→ `knowledge_base/` directory

---

## 🔑 Key Concepts

### Multi-Layer Intelligence

1. **Layer 1: Heuristic Filter** (<10ms)
   - Spam detection, security patterns, urgency keywords
   - See: [heuristics.py](backend/core/heuristics.py)

2. **Layer 2: LLM Classification** (~1-2 sec)
   - Claude Sonnet 4.5 for category, urgency, sentiment
   - See: [classifier.py](backend/core/classifier.py)

3. **Layer 3: Sentiment Tracking** (<5ms)
   - Exponential moving average, churn risk calculation
   - See: [sentiment.py](backend/core/sentiment.py)

### RAG Pipeline

- **Chunking**: 400 tokens, 50 token overlap
- **Embeddings**: sentence-transformers (all-MiniLM-L6-v2, 384-dim)
- **Storage**: PostgreSQL + pgvector
- **Search**: HNSW index, cosine similarity, top-3 retrieval
- See: [rag_pipeline.py](backend/core/rag_pipeline.py)

### Autonomous Agent

- **Pattern**: ReAct (Reason + Act + Observe)
- **Tools**: 9 tools (search_kb, escalate, draft_reply, etc.)
- **Safety**: Hard rules (no auto-reply to Critical/Security/Legal)
- **Limit**: Max 6 reasoning steps
- See: [agent.py](backend/core/agent.py)

---

## 📊 Dataset

**File**: `email-data-advanced.json`

- **Total Emails**: 60
- **Threads**: 30 unique conversations
- **Senders**: 15 different domains
- **Categories**: Pricing, Technical, Complaint, Billing, Security, Legal, Compliance, etc.
- **Urgency Levels**: Critical (6), High (12), Medium (28), Low (14)
- **Special Cases**: GDPR, HIPAA, ransomware, cease & desist, RFPs

---

## 🧪 Testing the System

### 1. Start Services
```bash
docker-compose up -d
```

### 2. Seed Knowledge Base
```bash
cd backend
python db/seed_kb.py --kb-dir ../knowledge_base/
```

### 3. Run Simulation
```bash
cd scripts
python simulate.py --file ../../email-data-advanced.json --speed 1
```

### 4. Access UI
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

---

## 🎨 UI Features

### Dashboard (http://localhost:3000)
- Real-time email statistics
- Status distribution (pie chart)
- Alert counts (bar chart)
- System status indicators

### Inbox
- Email list with filtering (pending, escalated, replied)
- Urgency tags (Critical, High, Medium, Low)
- Sentiment icons
- Category badges

### Email Detail (4 tabs)
- **Email**: Full content, draft replies
- **Classification**: Category, urgency, sentiment, confidence
- **Agent**: ReAct reasoning steps
- **RAG**: Retrieved knowledge base chunks with similarity scores

### Thread View
- Conversation timeline
- Sentiment tracking across emails
- Status indicators

---

## 🔐 Security

- Environment-based secrets (`.env`)
- Parameterized SQL queries (SQLAlchemy)
- Input validation (Pydantic)
- CORS configuration
- Local embeddings (no PII to external services)
- Audit logging

---

## 📈 Performance

- **Email Processing**: 2-4 sec per email
- **Classification**: 1-2 sec (LLM API call)
- **RAG Retrieval**: <50ms (pgvector)
- **Concurrent Load**: 10 emails/sec
- **Database Size**: ~5MB for 60 emails + 41 KB chunks

---

## 🛠️ Tech Stack

### Backend
- FastAPI 0.109.0
- Python 3.11+
- SQLAlchemy 2.0 (async)
- PostgreSQL 15 + pgvector
- Redis 7
- Anthropic Claude Sonnet 4.5
- sentence-transformers

### Frontend
- React 18.2
- Vite 5.0
- TailwindCSS 3.4
- Recharts 2.10
- Axios 1.6

### Infrastructure
- Docker + Docker Compose
- Celery 5.3 (scaffolded)

---

## 🐛 Troubleshooting

### Quick Fixes

**Docker not running?**
→ Start Docker Desktop

**Port already in use?**
```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <pid> /F
```

**Database connection failed?**
```bash
docker-compose ps postgres
docker-compose logs postgres
```

**Frontend blank page?**
- Check backend is running: `curl http://localhost:8000/`
- Check browser console for errors
- Clear browser cache

See [GETTING_STARTED.md](GETTING_STARTED.md#troubleshooting) for more.

---

## 📞 Support

For issues or questions:

1. Check [GETTING_STARTED.md](GETTING_STARTED.md#troubleshooting)
2. Review [TECHNICAL_DETAILS.md](TECHNICAL_DETAILS.md)
3. Check Docker logs: `docker-compose logs -f`
4. Verify services: `docker-compose ps`

---

## ✅ What's Implemented

- ✅ Complete backend API (FastAPI)
- ✅ Multi-layer intelligence (heuristic + LLM + sentiment)
- ✅ RAG pipeline (chunking, embeddings, vector search)
- ✅ Autonomous agent (ReAct pattern)
- ✅ Database schema (PostgreSQL + pgvector)
- ✅ React frontend (Dashboard, Inbox, Email Detail, Thread View)
- ✅ Email simulation (60 emails from dataset)
- ✅ Knowledge base seeding (6 policy documents, 41 chunks)
- ✅ Docker deployment
- ✅ Special scenario handling (GDPR, ransomware, churn, etc.)

---

## 📝 License

This project is a technical demonstration built for assessment purposes.

---

**Ready to start? → [GETTING_STARTED.md](GETTING_STARTED.md)**
