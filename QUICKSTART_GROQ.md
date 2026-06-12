# Quick Start Guide - SenAI with Groq

This project has been configured to use **Groq API** with your API key already set up!

## What's Different with Groq?

- **Model**: Using `llama-3.3-70b-versatile` (fast and capable)
- **Speed**: Groq offers extremely fast inference (~10-50 tokens/sec)
- **Cost**: Free tier includes generous usage limits

## How to Run

### Option 1: Quick Start (Recommended)

Just run these commands:

```cmd
cd backend
pip install -r ..\requirements.txt
cd ..
docker-compose up -d
cd backend
python db\seed_kb.py --kb-dir ..\knowledge_base\
cd scripts
python simulate.py --file ..\..\email-data-advanced.json --speed 1
```

Then open: **http://localhost:3000**

### Option 2: Step-by-Step

#### 1. Install Python Dependencies

```cmd
cd backend
pip install -r ..\requirements.txt
```

This will install the Groq SDK and all other dependencies.

#### 2. Start Docker Services

```cmd
cd ..
docker-compose up -d
```

Wait 30 seconds for PostgreSQL and Redis to start.

#### 3. Seed Knowledge Base

```cmd
cd backend
python db\seed_kb.py --kb-dir ..\knowledge_base\
```

You should see:
```
[pricing_policy.md]    → 8 chunks embedded ✓
[sla_policy.md]        → 6 chunks embedded ✓
...
Total: 41 chunks in vector store
```

#### 4. Start Backend Server

Open a new terminal:

```cmd
cd backend
uvicorn main:app --reload --port 8000
```

#### 5. Start Frontend

Open another terminal:

```cmd
cd frontend
npm install
npm run dev
```

#### 6. Run Email Simulation

Open another terminal:

```cmd
cd backend\scripts
python simulate.py --file ..\..\email-data-advanced.json --speed 1
```

#### 7. Open Browser

Go to: **http://localhost:3000**

## What You'll See

### Dashboard
- Real-time email statistics
- Status distribution charts
- Critical alerts count

### Inbox
- All 60 processed emails
- Filter by status (pending, escalated, replied)
- Urgency levels and categories

### Email Details
Click any email to see:
- **Email tab**: Full content and AI-generated draft
- **Classification tab**: Category, urgency, sentiment by Llama 3.3
- **Agent tab**: Step-by-step reasoning (ReAct pattern)
- **RAG tab**: Retrieved knowledge base chunks

## Groq Performance

Expected processing times with Groq:
- **Classification**: ~0.5-1 sec (faster than Claude!)
- **Agent reasoning**: ~0.5-1 sec
- **Total per email**: ~1-2 sec (vs 2-4 sec with Claude)

## Troubleshooting

### "GROQ_API_KEY not found"

Your API key is already set in `backend\.env`. If you see this error:

```cmd
cd backend
notepad .env
```

Make sure it contains:
```
GROQ_API_KEY=your_groq_api_key_here
```

### "Rate limit exceeded"

Groq free tier limits:
- **Requests per minute**: 30
- **Tokens per minute**: 14,400

If you hit the limit, the simulation will slow down automatically. Just wait a moment.

### "Module 'groq' not found"

```cmd
cd backend
pip install groq==0.4.1
```

## API Key Already Configured

✅ Your Groq API key is already set in:
- `backend\.env`
- `docker-compose.yml`
- `.env.example` (as template)

You don't need to do any manual configuration!

## Fast Test

Want to see it work quickly? Run just 5 emails:

```cmd
cd backend\scripts
python simulate.py --file ..\..\email-data-advanced.json --speed 1 | head -n 20
```

Then check http://localhost:3000

## What's Next?

1. **Explore the Dashboard** - See real-time stats
2. **Check Email Details** - View AI reasoning
3. **Test Special Cases** - Look for GDPR, security alerts, churn
4. **Review Agent Logs** - See ReAct pattern in action

## Key Features to Test

- **msg_002** - Critical P0 outage (should escalate, not auto-reply)
- **msg_038** - Ransomware threat (security escalation)
- **msg_052** - GDPR request (legal flag + compliance)
- **Karen thread** - Churn risk detection across 3 emails
- **Alice thread** - Multi-email conversation with context

Enjoy exploring SenAI powered by Groq! 🚀
