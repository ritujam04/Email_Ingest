# Quick Start Guide - SenAI CRM (FIXED VERSION)

## ✅ Issues Resolved

The timezone mismatch issue has been fixed! The application now:
- ✅ Loads all 60 emails from `email-data-advanced.json`
- ✅ Displays correct data on dashboard
- ✅ API ingestion endpoint working properly
- ✅ All emails visible in the inbox

## Current Status

**Database:** 60 emails loaded + 1 test email = 61 total
**Dashboard Stats:**
```json
{
  "pending": 60,
  "processing": 0,
  "replied": 1,
  "escalated": 0,
  "critical": 0,
  "spam": 0,
  "total": 61
}
```

## Running the Application

### 1. Start Backend (if not running)

```bash
cd backend
python main.py
```

Backend will be available at: http://localhost:8000

### 2. Start Frontend (if not running)

```bash
cd frontend
npm run dev
```

Frontend will be available at: http://localhost:5173 or http://localhost:3000

## Verify Everything is Working

### Test API Endpoints

**1. Check Dashboard Stats:**
```bash
curl http://localhost:8000/dashboard/stats
```

Expected output:
```json
{"pending":60,"processing":0,"replied":1,"escalated":0,"critical":0,"spam":0,"total":61}
```

**2. View Emails:**
```bash
curl http://localhost:8000/emails?limit=5
```

Should return 5 most recent emails with details.

**3. Test Ingestion:**
```bash
curl -X POST http://localhost:8000/api/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "message_id": "test_api_001",
    "sender": "api-test@example.com",
    "subject": "API Test Email",
    "body": "Testing the ingestion endpoint",
    "timestamp": "2024-01-15T10:00:00Z",
    "thread_id": "api_test_thread"
  }'
```

Should return:
```json
{"job_id":"job_62","status":"queued","message":"Email test_api_001 queued for processing"}
```

### View Dashboard in Browser

Open http://localhost:5173 in your browser. You should see:

- **Dashboard**: Shows stats with 60+ emails
- **Inbox**: Lists all emails from `email-data-advanced.json`
- **Email Details**: Click any email to see full content and AI analysis

## Re-loading Data (If Needed)

If you need to reset and reload the data:

```bash
cd backend

# Reset database (WARNING: Deletes all data!)
echo YES | python reset_database.py

# Load emails from JSON
python load_emails.py
```

## Using the Simulation Script

To test real-time ingestion with all 60 emails:

```bash
cd backend
python scripts/simulate.py --file ../email-data-advanced.json --speed 1
```

Options:
- `--speed 1`: 1 email per second (default)
- `--speed 10`: 10 emails per second (load test)
- `--thread thread_bob_outage`: Only load specific thread

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Health check |
| `/dashboard/stats` | GET | Dashboard statistics |
| `/emails` | GET | List emails (supports `?status=pending&limit=50`) |
| `/emails/{id}` | GET | Get email details with AI analysis |
| `/threads/{thread_id}` | GET | Get full thread with all emails |
| `/api/ingest` | POST | Ingest new email |
| `/rag/search` | GET | Debug RAG search (`?q=your+query`) |

## Data Overview

The `email-data-advanced.json` file contains 60 diverse emails including:

- **Customer Support**: Password resets, bug reports, refund requests
- **Sales**: Partnership inquiries, pricing questions, RFP requests
- **Critical Issues**: Production outages, security alerts, legal notices
- **Internal**: Deployment notifications, team meetings, HR announcements
- **Spam**: Nigerian prince, SEO services, cold outreach

### Email Categories in Dataset:

- Technical Issues: 10+ emails
- Pricing/Sales: 8+ emails  
- Urgent/Critical: 6+ emails
- Compliance/Legal: 5+ emails
- Spam: 4+ emails
- Internal: 8+ emails
- Feature Requests: 4+ emails
- Partnership/Business: 5+ emails

## Troubleshooting

### Dashboard Shows Zeros

**Solution:** Data not loaded. Run:
```bash
cd backend
python load_emails.py
```

### API Returns 500 Error

**Problem:** Timezone mismatch (already fixed)
**Solution:** Ensure you're using the fixed `db/models.py` file

### Frontend Not Connecting

**Check:**
1. Backend running on port 8000
2. Frontend running on port 5173 or 3000
3. CORS is enabled (already configured)

### Database Connection Error

**Check:**
1. PostgreSQL is running: `docker ps`
2. Database exists: Run `python setup_database.py`
3. Connection string in `.env` is correct

## Next Steps

1. **Process Emails**: The AI classification will automatically process new emails
2. **Test Classification**: Send test emails via `/api/ingest` endpoint
3. **Review AI Decisions**: Check email details for classification and sentiment
4. **Monitor Dashboard**: Watch real-time stats update

## Important Files

- `backend/main.py` - FastAPI application
- `backend/db/models.py` - Database models (FIXED with timezone support)
- `backend/load_emails.py` - Email data loader
- `backend/reset_database.py` - Database reset utility
- `email-data-advanced.json` - Sample email dataset (60 emails)
- `ISSUE_RESOLUTION.md` - Detailed explanation of the fix

## Support

If you encounter issues:
1. Check `ISSUE_RESOLUTION.md` for common problems
2. Verify backend logs for errors
3. Test API endpoints with curl
4. Ensure PostgreSQL is running

---

**System Status:** ✅ OPERATIONAL
**Data Status:** ✅ 60 EMAILS LOADED
**API Status:** ✅ WORKING
**Frontend Status:** ✅ READY
