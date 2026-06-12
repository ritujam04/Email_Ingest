# Complete Step-by-Step Instructions to Run SenAI

## Prerequisites

✅ Python 3.11+ installed  
✅ Node.js 20+ installed  
✅ Docker Desktop installed and running  
✅ Groq API key configured (already done)

---

## Step-by-Step Instructions

### Step 1: Start Docker Containers

Open Command Prompt in the SenAI folder:

```cmd
cd D:\Self_Learn\Placement\Companies_Project\SenAI
docker-compose up -d
```

Wait 30 seconds for containers to start. Verify they're running:

```cmd
docker ps
```

You should see:
- `senai_postgres`
- `senai_redis`
- `senai_backend`
- `senai_frontend`

---

### Step 2: Enable pgvector Extension

```cmd
docker exec -it senai_postgres psql -U postgres -d senai_crm -c "CREATE EXTENSION IF NOT EXISTS vector;"
```

You should see:
```
NOTICE:  extension "vector" already exists, skipping
CREATE EXTENSION
```

---

### Step 3: Seed Knowledge Base (One-time setup)

```cmd
cd backend
python db\seed_kb.py --kb-dir ..\knowledge_base\
```

You should see:
```
[api_docs.md]           → X chunks embedded ✓
[compliance_faq.md]     → X chunks embedded ✓
[escalation_matrix.md]  → X chunks embedded ✓
[pricing_policy.md]     → X chunks embedded ✓
[refund_policy.md]      → X chunks embedded ✓
[sla_policy.md]         → X chunks embedded ✓
Total: 11 chunks in vector store
HNSW index created for fast vector search
```

---

### Step 4: Start Backend Server

**Keep this terminal open!**

```cmd
uvicorn main:app --reload --port 8000
```

You should see:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete.
```

**✅ Backend is now running on http://localhost:8000**

---

### Step 5: Start Frontend (Open NEW Terminal)

Open a **new Command Prompt** window:

```cmd
cd D:\Self_Learn\Placement\Companies_Project\SenAI\frontend
npm install
npm run dev
```

You should see:
```
VITE v5.4.21  ready in 391 ms
➜  Local:   http://localhost:3000/  (or 3001 if 3000 is busy)
```

**✅ Frontend is now running on http://localhost:3000 or http://localhost:3001**

---

### Step 6: Run Email Simulation (Open ANOTHER NEW Terminal)

Open **another new Command Prompt** window:

```cmd
cd D:\Self_Learn\Placement\Companies_Project\SenAI\backend\scripts
python simulate.py --file ..\..\email-data-advanced.json --speed 1
```

You should see:
```
======================================================================
Email Ingestion Simulation
======================================================================
Total emails: 60
Speed: 1 emails/second
API: http://localhost:8000
======================================================================

✓ [msg_001] alice.smith@greenlight-npo.org: Question about pricing
✓ [msg_002] bob.jones@enterprise.net: URGENT: Production System Down
✓ [msg_003] spam.bot@marketing-guru.io: Boost your SEO by 300%
...
```

**✅ Emails are being processed!**

---

### Step 7: Open Browser

Go to: **http://localhost:3000** (or **http://localhost:3001** if 3000 was busy)

You should see:
- **Dashboard** with real-time statistics
- Total emails count increasing
- Status distribution charts
- Processing metrics

---

## What You Should Have Running

After following all steps, you should have **3 terminal windows open**:

1. **Terminal 1 (Backend):**
   ```
   D:\...\SenAI\backend> uvicorn main:app --reload --port 8000
   INFO: Uvicorn running on http://127.0.0.1:8000
   ```

2. **Terminal 2 (Frontend):**
   ```
   D:\...\SenAI\frontend> npm run dev
   ➜  Local:   http://localhost:3000/
   ```

3. **Terminal 3 (Simulation):**
   ```
   D:\...\SenAI\backend\scripts> python simulate.py ...
   ✓ [msg_001] alice.smith@...
   ```

---

## Quick Verification Checklist

✅ Docker containers running: `docker ps`  
✅ Backend responding: Open http://localhost:8000 in browser  
✅ Frontend loading: Open http://localhost:3000 in browser  
✅ Emails processing: Check simulation terminal for ✓ marks  
✅ Dashboard updating: Refresh browser to see new emails  

---

## After Simulation Completes

Once all 60 emails are processed:

### 1. View Dashboard
- Total emails: 60
- See status breakdown (pending, escalated, replied)
- View charts and statistics

### 2. Browse Inbox
- Click "Inbox" tab
- Filter by status
- See all processed emails with urgency levels

### 3. View Email Details
Click any email to see 4 tabs:
- **Email:** Full content and draft replies
- **Classification:** Category, urgency, sentiment (by Llama 3.3)
- **Agent:** ReAct reasoning steps
- **RAG:** Retrieved knowledge base chunks

### 4. View Thread Conversations
- Click a thread ID to see full conversation timeline
- See how context is maintained across multiple emails

---

## Test These Interesting Emails

After simulation, search for:

1. **msg_002** - Critical P0 outage (Bob)
   - Should be escalated, no auto-reply

2. **msg_038** - Ransomware threat
   - Security category, immediate escalation

3. **msg_052** - GDPR request
   - Compliance category, legal flag

4. **msg_006, 018, 033** - Karen thread
   - Declining sentiment, churn risk detection

5. **msg_001, 005, 014, 041** - Alice thread
   - Multi-email conversation with context

---

## Stopping the Project

When you're done:

1. Press `Ctrl+C` in each terminal to stop:
   - Simulation (Terminal 3)
   - Frontend (Terminal 2)
   - Backend (Terminal 1)

2. Stop Docker containers:
   ```cmd
   docker-compose down
   ```

---

## Restarting the Project

Next time you want to run it:

1. **Start Docker:** `docker-compose up -d`
2. **Start Backend:** `cd backend && uvicorn main:app --reload --port 8000`
3. **Start Frontend:** `cd frontend && npm run dev`
4. **Run Simulation:** `cd backend\scripts && python simulate.py --file ..\..\email-data-advanced.json --speed 1`

**Note:** You don't need to seed the knowledge base again - it's already in the database!

---

## Troubleshooting

### Backend won't start
- Check if port 8000 is free: `netstat -ano | findstr :8000`
- Check `.env` file exists in `backend\.env`

### Frontend won't start
- Run `npm install` in frontend folder first
- If port 3000 is busy, it will use 3001 automatically

### Emails failing to process
- Make sure backend is running (check http://localhost:8000)
- Check backend terminal for error messages

### Docker containers not running
- Open Docker Desktop
- Run `docker-compose up -d`
- Wait 30 seconds

---

## Access Points

- **Frontend Dashboard:** http://localhost:3000 (or 3001)
- **Backend API:** http://localhost:8000
- **API Documentation:** http://localhost:8000/docs
- **Database:** localhost:5432 (user: postgres, password: password)

---

## Summary

✅ **3 Terminals Required:**
1. Backend server (uvicorn)
2. Frontend dev server (npm)
3. Email simulation (python)

✅ **Browser:**
- Open http://localhost:3000 or 3001

✅ **Processing Time:**
- 60 emails at 1 email/sec = ~2 minutes
- With Groq's speed: ~1-2 sec per email

That's it! You now have a fully functional AI-powered CRM intelligence system! 🚀
