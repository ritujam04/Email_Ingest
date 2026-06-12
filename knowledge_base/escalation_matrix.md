# Escalation Matrix

## Urgency Classification

### Critical (P0)
**Definition:** Production system down, data loss, security breach, ransomware, legal threat
**Examples:**
- "Production server is not responding"
- "We have exfiltrated your data"
- "Cease and desist"
- Login attempts from suspicious locations

**Response:**
- Immediate escalation to on-call engineer
- Never auto-reply
- Security threats → security@senai.io
- Legal threats → legal@senai.io
- CC: leadership@senai.io

### High (P1)
**Definition:** Major feature broken, major customer at risk of churn, urgent compliance request
**Examples:**
- API integration failing for customer launch
- Customer threatening to cancel after multiple ignored emails
- GDPR/HIPAA urgent request with deadline
- 3+ consecutive negative sentiment emails from same sender

**Response:**
- Escalate to support team lead
- Human review required before any reply
- Response SLA: Based on customer plan (see sla_policy.md)

### Medium (P2)
**Definition:** Minor feature issue, billing question, feature request
**Examples:**
- Password reset not working
- Pro-rata billing question
- Feature request inquiry

**Response:**
- Queue for standard support
- Auto-reply acceptable with draft review
- Can be handled by knowledge base + RAG

### Low (P3)
**Definition:** General inquiry, newsletter, informational
**Examples:**
- Partnership inquiry
- Media inquiry
- General product questions

**Response:**
- Standard support queue
- Auto-reply with relevant KB article
- Review within 3-5 business days

## Category-Based Escalation

### Security
**Triggers:**
- Breach notification
- Ransomware/extortion
- Suspicious login alerts
- Penetration testing reports

**Escalation Path:**
1. security@senai.io (immediate)
2. CTO (within 1 hour)
3. Legal (if threat of exposure)

**Never:**
- Auto-reply
- Acknowledge specifics of the breach
- Promise anything

### Legal
**Triggers:**
- Cease and desist
- Subpoena
- DMCA notice
- Trademark/patent claims

**Escalation Path:**
1. legal@senai.io (immediate)
2. General Counsel (within 2 hours)
3. Outside counsel (if litigation threat)

**Never:**
- Reply without legal review
- Admit fault
- Make commitments

### Compliance (GDPR/HIPAA)
**Triggers:**
- "GDPR", "Article 20", "right to erasure"
- "HIPAA", "BAA", "PHI"
- "data portability", "data deletion"

**Escalation Path:**
1. compliance@senai.io (immediate)
2. DPO (Data Protection Officer) within 24 hours
3. Auto-acknowledgment: "We have received your request and will respond within the statutory 30-day period."

**Timeline:**
- GDPR: 30 days (can extend to 60 with notification)
- HIPAA BAA: Requires legal review (3-5 days)

### Refund/Churn Risk
**Triggers:**
- Multiple emails with no response (3+)
- Sentiment score < -0.6 for 3+ consecutive emails
- "cancel", "refund", "review", "Trustpilot", "G2", "Twitter"
- Payment failed + service suspension warning

**Escalation Path:**
1. Customer success team
2. Check account value:
   - If >$500/month → Account manager (immediate)
   - If long-term customer → Retention offer (see refund_policy.md)
3. Trigger web intelligence scraper (check G2/Trustpilot)

**Response Strategy:**
- Empathetic acknowledgment
- Offer retention discount (if eligible)
- Human response required (no auto-reply)

### Enterprise Accounts
**Identification:**
- Email domain in enterprise_accounts table
- Plan = Enterprise
- Monthly value > $2,000

**Special Handling:**
- All emails CC to account manager
- Escalation to dedicated support channel
- SLA: 15-minute response for P0, 1-hour for P1
- Never auto-reply (always human review)

### RFP / Large Deal
**Triggers:**
- "RFP", "proposal", "contract value > $X"
- "BigCorp", "enterprise", "5000+ employees"

**Escalation Path:**
1. sales@senai.io (immediate)
2. Head of Sales (within 4 hours)
3. Create deal tracking ticket in CRM

**Response:**
- Human-drafted reply
- Assign dedicated contact
- Provide timeline for response

## Contact Sentiment Tracking

### Churn Risk Score
Formula: `exponential_moving_average(sentiment_scores, alpha=0.3)`

**Thresholds:**
- `< -0.5`: High churn risk → Escalate to customer success
- `< -0.7`: Critical churn risk → Escalate to account manager + retention offer
- `3 consecutive negative + 0 replies`: Immediate escalation to leadership

### Escalation Actions
1. Flag contact record with churn risk tag
2. Trigger web intelligence scraper (check public reviews)
3. Generate retention brief with:
   - Thread summary
   - Sentiment trend graph
   - Suggested retention offer
   - Public reputation risk assessment

## Internal Emails

**Detection:**
- Sender domain matches `@internal.com`, `@company.com`, `@senai.io`
- Or explicit `category: Internal`

**Handling:**
- Route to internal thread view (not customer inbox)
- No auto-reply
- No escalation (unless security-related)

## Auto-Reply Rules

**Never auto-reply if:**
- Urgency = Critical
- Category = Security, Legal, Compliance
- Contact is flagged VIP or Enterprise
- Sentiment score < -0.5
- Confidence score < 0.70
- Thread has 3+ unanswered emails

**Auto-reply acceptable if:**
- Urgency = Low or Medium
- Category = Billing Question, Feature Request, General Inquiry
- Confidence score > 0.80
- RAG retrieved relevant knowledge base chunk
- Draft includes citation to KB source

**Human review required:**
- Conflicting signals (positive sentiment + refund demand)
- Ambiguous intent
- Novel scenario (not covered in KB)
