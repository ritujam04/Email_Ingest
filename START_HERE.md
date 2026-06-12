# 🚀 START HERE - SenAI with Groq

## ✅ Your Setup is Complete!

Your Groq API key is already configured throughout the project. You're ready to run!

---

## 🎯 Three Ways to Run

### Option 1: ONE CLICK (Easiest!) ⭐

**Just double-click:** `run.bat`

This will:
1. ✅ Install Python dependencies
2. ✅ Start Docker (PostgreSQL + Redis)
3. ✅ Seed knowledge base (41 chunks)
4. ✅ Start backend server
5. ✅ Start frontend
6. ✅ Run email simulation (60 emails)

**Then open:** http://localhost:3000

---

### Option 2: Quick Commands

```cmd
cd backend
pip install -r ..\requirements.txt
docker-compose up -d
python db\seed_kb.py --kb-dir ..\knowledge_base\
uvicorn main:app --reload --port 8000
```

**In new terminal:**
```cmd
cd frontend
npm run dev
```

**In another terminal:**
```cmd
cd backend\scripts
python simulate.py --file ..\..\email-data-advanced.json --speed 1
```

**Then open:** http://localhost:3000

---

### Option 3: Read Full Guide

See **[README_GROQ.md](README_GROQ.md)** for detailed instructions.

---

## 📊 What You'll See

### After Running

- **Dashboard** - Real-time email stats with charts
- **Inbox** - All 60 processed emails with filters
- **Email Details** - AI classification, agent reasoning, RAG context
- **Thread View** - Full conversation timelines

### Processing Time

- **Per email**: 1-2 seconds (Groq is fast!)
- **Total**: ~2 minutes for all 60 emails

---

## 🔑 Your Configuration

**API Key:** Get your free API key from https://console.groq.com/keys

**Model:** Llama 3.3 70B Versatile (via Groq)

**Already configured in:**
- ✅ `backend/.env`
- ✅ `docker-compose.yml`
- ✅ `.env.example`

---

## 🎯 Test These Cool Features

After the simulation completes, search for:

### 1. Critical P0 Incident
**Email ID:** msg_002 (Bob - Production Down)
- ❌ No auto-reply (safety rule)
- ✅ Escalated to engineering
- 💡 Agent reasoning explains why

### 2. Security Threat
**Email ID:** msg_038 (Ransomware)
- 🚨 Security category detected
- ✅ Immediate escalation
- ❌ No reply sent (correct behavior)

### 3. GDPR Request
**Email ID:** msg_052 (Data Export)
- 🔒 Compliance category
- ⚖️ Legal flag set
- 📝 30-day timeline acknowledged

### 4. Churn Risk
**Thread:** Karen (msg_006, 018, 033)
- 📉 Sentiment declining across 3 emails
- 😡 Churn risk score increases
- 🎯 Retention workflow triggered

### 5. Multi-Email Context
**Thread:** Alice (msg_001, 005, 014, 041)
- 💬 4 emails in conversation
- 🧠 Context maintained throughout
- 💰 Pricing policy retrieved from KB

---

## 💡 Quick Tips

### Fast Mode (10 emails/sec)
```cmd
python simulate.py --file ..\..\email-data-advanced.json --speed 10
```

### Single Thread Test
```cmd
python simulate.py --thread thread_alice_pricing
```

### View API Docs
http://localhost:8000/docs

---

## 🐛 Common Issues

### "Docker not running"
→ Start Docker Desktop

### "Port 8000 in use"
```cmd
netstat -ano | findstr :8000
taskkill /PID <pid> /F
```

### "groq not found"
```cmd
pip install groq==0.4.1
```

### Frontend blank page
→ Refresh browser or check http://localhost:8000 works first

---

## 📚 More Information

- **[README_GROQ.md](README_GROQ.md)** - Full Groq setup guide
- **[QUICKSTART_GROQ.md](QUICKSTART_GROQ.md)** - Step-by-step details
- **[GROQ_CHANGES_SUMMARY.md](GROQ_CHANGES_SUMMARY.md)** - What changed
- **[INDEX.md](INDEX.md)** - Complete documentation index

---

## 🎉 Ready?

**Run:** `run.bat`

**Then open:** http://localhost:3000

**Enjoy your AI-powered CRM intelligence system!** 🚀

---

## ⚡ Why Groq?

- **10x Faster** than traditional APIs
- **Free Tier** with generous limits
- **Excellent Quality** (Llama 3.3 70B)
- **Low Latency** (<1 sec per request)

Your API key is already configured. Just run and enjoy!
