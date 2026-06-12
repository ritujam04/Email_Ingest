# Service Level Agreement (SLA) Policy

## Uptime Guarantee

### Standard & Pro Plans
- **Uptime:** 99.5% monthly uptime
- **Measurement:** Calculated as (total_minutes - downtime_minutes) / total_minutes
- **Exclusions:** Scheduled maintenance (pre-announced 7 days), force majeure

### Enterprise Plans
- **Uptime:** 99.9% monthly uptime
- **Measurement:** Same as above
- **Exclusions:** Same as above

## Response Time SLAs

### Priority Definitions
- **P0 (Critical):** Production system down, data loss, security breach
- **P1 (High):** Major feature broken, significant performance degradation
- **P2 (Medium):** Minor feature broken, workaround available
- **P3 (Low):** Feature request, cosmetic issue

### Response Times by Plan

| Plan | P0 | P1 | P2 | P3 |
|------|----|----|----|----|
| Starter | 4 hours | 24 hours | 48 hours | 5 days |
| Standard | 2 hours | 12 hours | 24 hours | 3 days |
| Pro | 1 hour | 4 hours | 12 hours | 2 days |
| Enterprise | 15 minutes | 1 hour | 4 hours | 1 day |

## SLA Credits

When we fail to meet our uptime or response time SLA, you are entitled to a credit:

### Uptime Credit Formula
- **Standard/Pro:** credit = (downtime_minutes / 43200) × monthly_fee
- **Enterprise:** credit = (downtime_minutes / 43200) × monthly_fee × 2

### Response Time Credit
- Missed by up to 2x: 10% monthly credit
- Missed by 2-5x: 25% monthly credit
- Missed by >5x: 50% monthly credit

### Credit Cap
- Maximum credit per month: 100% of monthly subscription fee
- Credits issued as account credit, not cash refunds
- Credits must be claimed within 30 days of incident

## Root Cause Analysis (RCA)

For P0 incidents, we provide:
- **Preliminary report:** Within 24 hours
- **Full RCA report:** Within 5 business days
- **Contents:** Timeline, root cause, impact assessment, corrective actions, preventive measures

## Scheduled Maintenance

- **Frequency:** Maximum once per month
- **Notification:** 7 days advance notice via email
- **Window:** Saturday 2-4 AM EST (minimal impact window)
- **Duration:** Maximum 2 hours
