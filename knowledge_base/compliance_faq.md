# Compliance FAQ

## GDPR Compliance

### Data Subject Rights

**Right to Access**
- Users can request all personal data we hold
- Response time: 30 days
- Format: Machine-readable JSON export
- Request: email privacy@senai.io

**Right to Erasure ("Right to be Forgotten")**
- Users can request account deletion
- Timeline: Processed within 30 days
- Scope: All personal data permanently deleted (includes backups)
- Request: email privacy@senai.io with subject "GDPR Deletion Request"

**Right to Portability (Article 20)**
- Users can request data export in portable format
- Format: JSON or CSV
- Includes: All account data, contacts, emails, analytics
- Timeline: 30 days
- Request: email privacy@senai.io with subject "GDPR Data Export"

**Right to Rectification**
- Users can update incorrect personal data
- Available via dashboard: Settings → Profile → Edit
- Or email privacy@senai.io

### Data Processing

**Legal Basis:** Contract performance, legitimate interest, consent (where applicable)

**Data Processors:** We use the following sub-processors:
- AWS (hosting - US-EAST-1, EU-WEST-1)
- Anthropic (AI processing - data not retained)
- SendGrid (email delivery - data not retained beyond 30 days)

**Data Residency:**
- EU customers: Data stored in EU-WEST-1 (Ireland)
- US customers: Data stored in US-EAST-1 (Virginia)
- Custom: Enterprise customers can request specific regions

## HIPAA Compliance

### Business Associate Agreement (BAA)

**Availability:** Yes, for Enterprise plans only

**Requirements:**
1. Enterprise plan subscription
2. Signed BAA (contact legal@senai.io)
3. HIPAA compliance training for all users
4. Enable audit logging (included in Enterprise)

**Technical Safeguards:**
- Encryption at rest: AES-256
- Encryption in transit: TLS 1.3
- Access controls: Role-based (RBAC)
- Audit logs: 7-year retention
- Server location: HIPAA-compliant AWS regions

**Not HIPAA Compliant:**
- Starter, Standard, Pro plans (no BAA available)
- Third-party integrations (unless explicitly approved)

### Protected Health Information (PHI)

**Storage:** Only on Enterprise plans with signed BAA
**Access:** Limited to authorized users with MFA enabled
**Breach Notification:** Within 24 hours of discovery (as required by law)

## SOC 2 Type II

**Status:** SOC 2 Type II certified (current report available)

**Request Report:**
- Email compliance@senai.io
- Requires signed NDA
- Available for Enterprise prospects and customers

**Audit Scope:**
- Security
- Availability
- Confidentiality
- Processing Integrity

**Latest Audit:** October 2023 (annual recertification)

## ISO 27001

**Status:** ISO 27001:2013 certified

**Certificate:** Available on request (email compliance@senai.io)

**Scope:** Information security management system covering:
- Application security
- Infrastructure security
- Access controls
- Incident response
- Business continuity

## Data Security

### Encryption

**At Rest:**
- Database: AES-256 encryption
- File storage: AES-256 encryption
- Backups: Encrypted before storage

**In Transit:**
- API: TLS 1.3 (minimum TLS 1.2)
- Web app: TLS 1.3 with HSTS enabled
- Internal services: Mutual TLS (mTLS)

### Access Controls

- **MFA:** Available on all plans, required for Enterprise
- **SSO:** Available on Enterprise plans (SAML 2.0, OAuth 2.0)
- **IP Whitelisting:** Available on Pro and Enterprise plans
- **Session timeout:** 30 minutes inactivity (configurable on Enterprise)

### Penetration Testing

- **Frequency:** Quarterly external pentest
- **Provider:** Third-party certified security firm
- **Report:** Executive summary available on request (Enterprise customers)

## Data Retention

### Active Accounts
- **User data:** Retained indefinitely while account active
- **Audit logs:** 7 years (HIPAA/SOC 2 requirement)
- **Backups:** 90 days rolling

### Cancelled Accounts
- **Grace period:** 90 days (account can be reactivated)
- **After 90 days:** Permanent deletion
- **Immediate deletion:** Available on request via privacy@senai.io

## Incident Response

### Security Breach Notification

**Timeline:**
- **Discovery to notification:** Within 72 hours (GDPR requirement)
- **Method:** Email to all affected users
- **Contents:** Nature of breach, data affected, remediation steps

**Customer Actions Required:**
- Review notification email
- Follow recommended security steps (password reset, etc.)
- Contact security@senai.io with questions

### Reporting a Security Issue

**Responsible Disclosure:**
- Email: security@senai.io
- PGP key: Available at senai.io/security
- Bug bounty: $100-$5,000 based on severity

## Compliance Questionnaires

For RFP and vendor assessment questionnaires:
- **Turnaround:** 5-10 business days
- **Contact:** compliance@senai.io
- **Common formats:** SIG, CAIQ, custom questionnaires accepted
