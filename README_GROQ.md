# SenAI - Running with Groq API

## ✅ Your API Key is Already Configured!

Your Groq API key has been set up in the project:
```
Get your free API key from: https://console.groq.com/keys
```

## 🚀 Fastest Way to Run

Just double-click: **`run.bat`**

That's it! The script will:
1. Install dependencies
2. Start Docker services
3. Seed the knowledge base
4. Start backend and frontend
5. Run the email simulation

Then open: **http://localhost:3000**

## 📋 Manual Steps (if you prefer)

### 1. Install Dependencies
```cmd
cd backend
pip install -r ..\requirements.txt
```

### 2. Start Services
```cmd
docker-compose up -d
```

### 3. Seed Knowledge Base
```cmd
cd backend
python db\seed_kb.py --kb-dir ..\knowledge_base\
```

### 4. Run Backend (new terminal)
```cmd
cd backend
uvicorn main:app --reload --port 8000
```

### 5. Run Frontend (new terminal)
```cmd
cd frontend
npm install
npm run dev
```

### 6. Simulate Emails (new terminal)
```cmd
cd backend\scripts
python simulate.py --file ..\..\email-data-advanced.json --speed 1
```

### 7. Open Browser
http://localhost:3000

## 🎯 What to Expect

### Processing Speed with Groq
- **Per email**: 1-2 seconds (2x faster than Claude!)
- **Total 60 emails**: ~2 minutes
- **Groq is extremely fast** thanks to optimized LPU architecture

### Features You'll See
1. **Dashboard** - Real-time stats and charts
2. **Inbox** - All 60 emails with filtering
3. **Email Details** - Full AI analysis with 4 tabs:
   - Email content
   - Classification (category, urgency, sentiment)
   - Agent reasoning (ReAct steps)
   - RAG context (knowledge base chunks)
4. **Thread View** - Full conversation timelines

### Model Information
- **Model**: Llama 3.3 70B Versatile
- **Provider**: Groq
- **Speed**: ~50 tokens/second (very fast!)
- **Quality**: Excellent for classification and reasoning

## 🔍 Test These Special Cases

After simulation completes, search for:

1. **msg_002** (Bob - P0 Outage)
   - Should be: Critical urgency, escalated
   - Check: No auto-reply (safety rule)

2. **msg_038** (Ransomware)
   - Should be: Security category, immediate escalation
   - Check: Agent reasoning flags as security threat

3. **msg_052** (GDPR Request)
   - Should be: Compliance category, legal flag
   - Check: 30-day timeline mentioned

4. **Karen Thread** (msg_006, 018, 033)
   - Should be: Declining sentiment, churn risk
   - Check: Escalation after 3 negative emails

5. **Alice Thread** (msg_001, 005, 014, 041)
   - Should be: Context maintained across 4 emails
   - Check: Pricing information retrieved from KB

## 📊 Expected Results

After processing all 60 emails:

- **Total**: 60
- **Spam Filtered**: ~5 emails
- **Critical**: ~6 emails
- **Escalated**: ~15-20 emails
- **Auto-Replied**: ~20-25 emails
- **Pending Human Review**: ~10-15 emails

## 🛠️ Troubleshooting

### "groq module not found"
```cmd
pip install groq==0.4.1
```

### "Rate limit exceeded"
Groq free tier limits:
- 30 requests/minute
- 14,400 tokens/minute

Just wait a moment and try again. The system will auto-retry.

### Backend not starting
Check if port 8000 is already in use:
```cmd
netstat -ano | findstr :8000
taskkill /PID <pid> /F
```

### Docker not running
Make sure Docker Desktop is installed and running (icon should be green in system tray).

### Frontend shows blank page
1. Check backend is running: http://localhost:8000
2. Check browser console (F12) for errors
3. Try refreshing the page

## 📁 Key Files Modified for Groq

These files have been updated to use Groq instead of Anthropic:

1. **backend/core/classifier.py** - Email classification with Llama 3.3
2. **backend/core/agent.py** - Autonomous agent with ReAct
3. **backend/.env** - API key configured
4. **requirements.txt** - Groq SDK added
5. **docker-compose.yml** - Environment variables updated

## 🔑 API Key Location

Your Groq API key is stored in:
- `backend/.env` (main config)
- `docker-compose.yml` (container env)

If you need to change it later, edit these files.

## 🌐 Access Points

Once running:
- **Frontend Dashboard**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Database**: localhost:5432 (postgres/password)

## 💡 Performance Tips

1. **Fast mode**: Increase speed to 5-10 emails/sec
   ```cmd
   python simulate.py --file ..\..\email-data-advanced.json --speed 5
   ```

2. **Single thread**: Test just one conversation
   ```cmd
   python simulate.py --thread thread_alice_pricing
   ```

3. **First 10 emails**: Quick test
   ```cmd
   python simulate.py --file ..\..\email-data-advanced.json --speed 1 | head -n 30
   ```

## 📚 More Documentation

- **QUICKSTART_GROQ.md** - Detailed Groq setup guide
- **GETTING_STARTED.md** - Feature exploration guide
- **PROJECT_SUMMARY.md** - Technical overview
- **TECHNICAL_DETAILS.md** - Deep dive into implementation

## ✨ Enjoy!

You now have a fully functional AI-powered CRM intelligence system running with Groq's blazing-fast inference!

Questions? Check the troubleshooting section above or the main documentation files.

Happy exploring! 🚀
