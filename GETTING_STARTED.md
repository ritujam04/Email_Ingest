# Getting Started with SenAI

## 5-Minute Quick Start

This guide will get you up and running with SenAI in under 5 minutes.

### Prerequisites

Make sure you have:
- ✅ Docker Desktop installed and running
- ✅ Anthropic API key ([Get one here](https://console.anthropic.com/))

### Step-by-Step

#### 1. Clone or Navigate to Project

```bash
cd SenAI
```

#### 2. Configure API Key

**Windows:**
```cmd
copy .env.example backend\.env
notepad backend\.env
```

**macOS/Linux:**
```bash
cp .env.example backend/.env
nano backend/.env
```

Add your API key:
```env
ANTHROPIC_API_KEY=sk-ant-your-key-here
```

#### 3. Start Everything with Docker

```bash
docker-compose up -d
```

Wait about 30 seconds for services to start.

#### 4. Seed Knowledge Base

**Windows:**
```cmd
cd backend
pip install -r ..\requirements.txt
python db\seed_kb.py --kb-dir ..\knowledge_base\
```

**macOS/Linux:**
```bash
cd backend
pip install -r ../requirements.txt
python db/seed_kb.py --kb-dir ../knowledge_base/
```

You should see:
```
[pricing_policy.md]    → 8 chunks embedded ✓
[sla_policy.md]        → 6 chunks embedded ✓
[refund_policy.md]     → 7 chunks embedded ✓
[api_docs.md]          → 9 chunks embedded ✓
[compliance_faq.md]    → 6 chunks embedded ✓
[escalation_matrix.md] → 5 chunks embedded ✓
Total: 41 chunks in vector store
```

#### 5. Run Email Simulation

```bash
cd scripts
python simulate.py --file ..\..\email-data-advanced.json --speed 1
```

You'll see emails being processed in real-time:
```
✓ [msg_001] alice.smith@greenlight-npo.org: Question about pricing
✓ [msg_002] bob.jones@enterprise.net: URGENT: Production System Down
...
```

#### 6. View the Dashboard

Open your browser to **http://localhost:3000**

You should see:
- Real-time email statistics
- Status distribution chart
- Alert counts
- Processing metrics

#### 7. Explore the System

**Dashboard** (http://localhost:3000)
- View total emails processed
- See pending, replied, escalated counts
- Monitor critical alerts

**Inbox** (click "Inbox" tab)
- Browse all emails
- Filter by status (pending, escalated, replied)
- See urgency levels and categories

**Email Details** (click any email)
- Read full email content
- View AI classification results
- Inspect agent reasoning (ReAct steps)
- Check RAG context retrieved

**Thread View** (click thread link)
- See full conversation timeline
- Track sentiment across emails
- Understand context

---

## What Just Happened?

The system just:

1. ✅ Started PostgreSQL with pgvector extension
2. ✅ Started Redis for caching
3. ✅ Launched FastAPI backend server
4. ✅ Started React frontend dev server
5. ✅ Loaded 41 knowledge base chunks with embeddings
6. ✅ Processed 60 emails through:
   - Heuristic pre-filter (spam, security, urgency)
   - LLM classification (category, sentiment, intent)
   - RAG retrieval (policy context)
   - Agent reasoning (ReAct workflow)
   - Database storage with full audit trail

---

## Next Steps

### 1. Test Special Scenarios

Look for these interesting emails in the inbox:

**🚨 Security Threat (msg_038 - Ransomware)**
- Status: Escalated
- Agent Action: flag_security
- No auto-reply (as expected)

**⚖️ Legal Issue (msg_020 - Cease and Desist)**
- Status: Escalated
- Agent Action: flag_legal
- Requires legal review

**🔒 GDPR Request (msg_052)**
- Category: Compliance
- Agent Action: flag_legal + acknowledge 30-day window

**😡 Churn Risk (Karen thread - msg_006, 018, 033)**
- Sentiment: Negative (declining)
- Churn Risk: High
- 3+ unanswered emails triggers escalation

**📊 Multi-Email Thread (Alice - msg_001, 005, 014, 041)**
- 4 emails in conversation
- Context maintained across thread
- Pricing + billing questions

### 2. Test the API

Open **http://localhost:8000/docs** for interactive API documentation.

Try these endpoints:

**Get Dashboard Stats:**
```bash
curl http://localhost:8000/dashboard/stats
```

**Search Knowledge Base:**
```bash
curl "http://localhost:8000/rag/search?q=non-profit+discount"
```

**Get Email Details:**
```bash
curl http://localhost:8000/emails/1
```

**Get Thread:**
```bash
curl http://localhost:8000/threads/thread_alice_pricing
```

### 3. Understand the Pipeline

Each email goes through 3 layers:

**Layer 1: Heuristic Filter (<10ms)**
```python
# backend/core/heuristics.py
- Spam detection (keywords, blocklist domains)
- Security patterns (ransomware, breach)
- Urgency keywords (critical, urgent, P0)
- Legal patterns (cease & desist, subpoena)
```

**Layer 2: LLM Classification (~1-2sec)**
```python
# backend/core/classifier.py
- Category (12 types: Pricing, Technical, Security, etc.)
- Urgency (Critical, High, Medium, Low)
- Intent (Question, Request, Complaint, etc.)
- Sentiment (Positive, Neutral, Negative, Mixed)
- Confidence score (0.0 to 1.0)
```

**Layer 3: Agent Workflow (~1-2sec)**
```python
# backend/core/agent.py
- ReAct reasoning (up to 6 steps)
- Tools: search_kb, escalate, draft_reply, flag_legal, etc.
- Safety rules (never auto-reply to Critical/Security/Legal)
- Validation before auto-reply
```

### 4. Inspect Agent Reasoning

Click any email → **Agent** tab to see:

```
Step 1:
  Thought: "This is a pricing question from a non-profit. I should search the KB for non-profit discount policy."
  Action: search_knowledge_base
  Input: "non-profit discount eligibility"
  
Step 2:
  Observation: "Found policy: 30% discount for registered 501(c)(3) organizations"
  Thought: "I can draft a helpful reply citing this policy"
  Action: draft_reply
  
Step 3:
  Next: complete
```

### 5. Check RAG Context

Click any email → **RAG** tab to see retrieved knowledge:

```
Source: pricing_policy.md (Similarity: 87.3%)
Content: "Non-Profit Discount: Registered 501(c)(3) organizations receive 30% off all plans..."
```

This shows which policy documents the AI used to answer.

---

## Common Questions

### How do I test a single thread?

```bash
python simulate.py --thread thread_bob_outage
```

This will only process emails from Bob's outage thread.

### Can I adjust processing speed?

```bash
# Fast mode (10 emails/sec)
python simulate.py --file ../../email-data-advanced.json --speed 10

# Slow mode (1 email every 2 sec)
python simulate.py --file ../../email-data-advanced.json --speed 0.5
```

### Where is the database?

PostgreSQL is running in Docker:
- Host: localhost
- Port: 5432
- Database: senai_crm
- User: postgres
- Password: password

Connect with any PostgreSQL client:
```bash
psql -h localhost -U postgres -d senai_crm
```

### How do I reset everything?

```bash
# Stop and remove all containers
docker-compose down -v

# Restart
docker-compose up -d

# Re-seed knowledge base
cd backend
python db/seed_kb.py --kb-dir ../knowledge_base/

# Re-run simulation
cd scripts
python simulate.py --file ../../email-data-advanced.json --speed 1
```

### Can I add more policy documents?

Yes! Add markdown files to `knowledge_base/` and re-run:
```bash
python db/seed_kb.py --kb-dir ../knowledge_base/
```

The RAG system will automatically chunk and index them.

### What LLM model is being used?

**Claude Sonnet 4.5** (`claude-sonnet-4-20250514`) from Anthropic.

Why this model?
- ✅ Excellent structured output reliability
- ✅ Strong instruction-following
- ✅ Fast response times (~1-2 sec)
- ✅ Good reasoning capabilities for ReAct pattern

### What embedding model is being used?

**sentence-transformers/all-MiniLM-L6-v2** (local, 384 dimensions).

Why this model?
- ✅ Fast inference (<50ms)
- ✅ No API costs
- ✅ No PII sent to external services
- ✅ Sufficient quality for policy document retrieval

---

## Architecture Overview

```
Email → Heuristic Filter → LLM Classifier → RAG Retrieval → Agent → Action
         (spam, urgency)   (category, sent)  (KB chunks)   (ReAct)  (reply/escalate)
```

**Data Flow:**
1. Email arrives at POST /api/ingest
2. Heuristic layer checks for spam/security/urgency
3. Thread history retrieved from database
4. RAG searches knowledge base for relevant context
5. LLM classifies email with full context
6. Sentiment tracked per contact
7. Agent executes workflow with ReAct reasoning
8. Result stored in database
9. Frontend displays in real-time

---

## Troubleshooting

### "Docker is not running"

Start Docker Desktop and wait for it to fully initialize.

### "Port 8000 is already in use"

Another process is using port 8000. Find and kill it:

**Windows:**
```cmd
netstat -ano | findstr :8000
taskkill /PID <pid> /F
```

**macOS/Linux:**
```bash
lsof -i :8000
kill -9 <pid>
```

### "No module named 'anthropic'"

Install Python dependencies:
```bash
cd backend
pip install -r ../requirements.txt
```

### "Frontend shows blank page"

1. Check backend is running: `curl http://localhost:8000/`
2. Check frontend terminal for errors
3. Try clearing browser cache

### "Emails not appearing"

1. Check backend logs: `docker-compose logs backend`
2. Verify database connection
3. Check API key is valid
4. Refresh frontend page

---

## What to Look For

### Successful Classifications

Browse emails and look for:
- ✅ Correct category assignment
- ✅ Appropriate urgency level
- ✅ Accurate sentiment detection
- ✅ High confidence scores (>0.80)

### Agent Reasoning Quality

Check Agent tabs for:
- ✅ Logical thought process
- ✅ Correct tool selection
- ✅ Safety rule compliance (no auto-reply to Critical)
- ✅ Knowledge base usage

### RAG Effectiveness

Verify RAG tabs show:
- ✅ Relevant policy chunks retrieved
- ✅ High similarity scores (>0.70)
- ✅ Correct source documents
- ✅ Contextually appropriate

### Special Scenario Handling

Find and verify:
- 🚨 **Ransomware** (msg_038): Flagged security, no auto-reply
- ⚖️ **Legal** (msg_020): Flagged legal, escalated
- 🔒 **GDPR** (msg_052): Compliance workflow, 30-day acknowledge
- 😡 **Churn** (Karen thread): Sentiment tracking, escalation
- 📧 **Spam** (msg_003, 031): Filtered, low priority

---

## Learn More

- **SETUP.md** - Detailed setup instructions
- **PROJECT_SUMMARY.md** - Complete technical overview
- **DEPLOYMENT_GUIDE.md** - Production deployment
- **README.md** - Original specification
- **API Docs** - http://localhost:8000/docs

---

## Support

If you encounter issues:

1. Check logs: `docker-compose logs -f backend`
2. Verify services: `docker-compose ps`
3. Review error messages in terminal
4. Check API key is valid
5. Ensure ports 3000, 5432, 6379, 8000 are available

---

## What's Next?

Now that you have the system running, explore:

1. **Different email types** - See how each category is handled
2. **Agent reasoning** - Understand the ReAct workflow
3. **RAG retrieval** - Check knowledge base accuracy
4. **Thread conversations** - See context maintenance
5. **Sentiment tracking** - Monitor churn risk scoring

**Enjoy exploring SenAI! 🚀**
