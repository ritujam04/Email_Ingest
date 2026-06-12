# API Documentation

## Authentication

All API requests require authentication via API key:

```
Authorization: Bearer YOUR_API_KEY
```

### API Key Management
- **Generation:** Dashboard → Settings → API Keys → Generate New Key
- **Scopes:** Read-only, Read-Write, Admin
- **Rotation:** Recommended every 90 days
- **Revocation:** Immediate via dashboard or API

## API Versions

### v1 (Legacy)
- **Status:** Deprecated, sunset planned for December 31, 2024
- **Base URL:** `https://api.senai.io/v1`
- **Authentication:** Simple API key in header

### v2 (Current)
- **Status:** Current stable version
- **Base URL:** `https://api.senai.io/v2`
- **Authentication:** Bearer token + `X-Workspace-ID` header
- **Breaking changes from v1:** 
  - Paginated responses (default 50 items)
  - Webhook signature validation required
  - New auth header format

## Rate Limits

Rate limits vary by plan:

| Plan | Requests/minute | Requests/hour | Burst |
|------|----------------|---------------|-------|
| Starter | 100 | 1,000 | 150 |
| Standard | 1,000 | 10,000 | 1,500 |
| Pro | 5,000 | 50,000 | 7,500 |
| Enterprise | Custom | Custom | Custom |

### Rate Limit Headers
```
X-RateLimit-Limit: 1000
X-RateLimit-Remaining: 847
X-RateLimit-Reset: 1698765432
```

### Exceeding Rate Limits
- **Response code:** 429 Too Many Requests
- **Retry-After header:** Seconds until rate limit resets
- **Backoff strategy:** Exponential backoff recommended

## Common Endpoints

### GET /v2/contacts
List all contacts in workspace

**Query Parameters:**
- `page` (integer): Page number (default: 1)
- `per_page` (integer): Items per page (default: 50, max: 100)
- `filter` (string): Filter by status (active, archived, blocked)

**Response:**
```json
{
  "data": [...],
  "pagination": {
    "page": 1,
    "per_page": 50,
    "total": 234,
    "total_pages": 5
  }
}
```

### POST /v2/events
Send event to webhook pipeline

**Required Headers:**
- `Authorization: Bearer YOUR_API_KEY`
- `X-Workspace-ID: workspace_abc123`
- `Content-Type: application/json`

**Body:**
```json
{
  "event_type": "contact.updated",
  "timestamp": "2023-10-15T14:30:00Z",
  "data": {...}
}
```

**Common 403 Error:**
Missing `X-Workspace-ID` header. V2 endpoints require workspace context.

### GET /v2/reports/{id}
Retrieve report by ID

**Response:**
```json
{
  "id": "rpt_123",
  "name": "Q3 Summary",
  "created_at": "2023-10-01T10:00:00Z",
  "row_count": 1234
}
```

## Webhooks

### Configuration
1. Dashboard → Integrations → Webhooks → Add Endpoint
2. Provide HTTPS URL (HTTP not supported)
3. Select events to subscribe to
4. Save secret key for signature validation

### Signature Validation (Required in v2)

All webhook payloads include a signature header:
```
X-Senai-Signature: sha256=abcdef123456...
```

**Validation:**
```python
import hmac
import hashlib

def verify_webhook(payload, signature, secret):
    expected = hmac.new(
        secret.encode(),
        payload.encode(),
        hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(f"sha256={expected}", signature)
```

### Retry Policy
- **Failed delivery:** Retry with exponential backoff
- **Schedule:** 1min, 5min, 30min, 2hr, 6hr
- **Max attempts:** 5
- **Failure notification:** Email to account admin

## Error Codes

| Code | Message | Resolution |
|------|---------|------------|
| 400 | Bad Request | Check request syntax |
| 401 | Unauthorized | Check API key |
| 403 | Forbidden | Check API key scopes or missing X-Workspace-ID |
| 404 | Not Found | Resource doesn't exist |
| 429 | Rate Limited | Wait and retry with backoff |
| 500 | Server Error | Retry or contact support |
| 503 | Service Unavailable | Maintenance or outage |

## Migration from v1 to v2

**Breaking Changes:**
1. Add `X-Workspace-ID` header to all requests
2. Update pagination handling (now paginated by default)
3. Implement webhook signature validation
4. Update auth header from `X-API-Key` to `Authorization: Bearer`

**Migration deadline:** December 31, 2024
**Support:** email api-support@senai.io
