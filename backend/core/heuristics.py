import re
from typing import Dict, List

# Layer 1: Heuristic Pre-filter (< 10ms)

SPAM_PATTERNS = [
    r"(?i)boost.*seo.*\d+%",
    r"(?i)limited.*offer.*click here",
    r"(?i)dear sir/madam",
    r"(?i)prince.*nigeria.*million",
    r"(?i)\$\d+.*claim.*share",
    r"(?i)collab.*post.*linkedin",
]

URGENCY_KEYWORDS = {
    "critical": [
        "urgent", "immediately", "asap", "critical", "emergency",
        "production.*down", "system.*down", "losing.*money",
        "P0", "incident", "outage", "breach"
    ],
    "high": [
        "important", "deadline", "launch.*hours", "need.*soon",
        "final.*warning", "escalat", "legal.*review", "churn"
    ],
    "medium": [
        "question", "issue", "problem", "not working", "broken",
        "help", "support", "assist"
    ]
}

SECURITY_PATTERNS = [
    r"(?i)suspicious.*login",
    r"(?i)breach",
    r"(?i)ransomware",
    r"(?i)exfiltrat",
    r"(?i)bitcoin|btc.*wallet",
    r"(?i)pay.*or.*publish",
    r"(?i)hacked|hack|hacker",
]

LEGAL_PATTERNS = [
    r"(?i)cease.*desist",
    r"(?i)trademark|patent|copyright",
    r"(?i)legal.*action",
    r"(?i)lawsuit|litigation|sue",
    r"(?i)subpoena",
    r"(?i)dmca",
]

COMPLIANCE_PATTERNS = [
    r"(?i)gdpr",
    r"(?i)article\s*20|right to (erasure|portability|access)",
    r"(?i)hipaa|baa|phi",
    r"(?i)data.*deletion|delete.*account",
    r"(?i)data.*export|data.*portability",
]

INTERNAL_DOMAINS = [
    "@internal.com",
    "@company.com",
    "@senai.io",
    "@ourplatform.com",
]

BLOCKLIST_DOMAINS = [
    "@marketing-guru.io",
    "@spammy-outreach.com",
    "@wealth-transfer.com",
    "@review-scraper.io",
    "@coldoutreach.com",
]


def heuristic_filter(sender: str, subject: str, body: str) -> Dict:
    """
    Layer 1 heuristic filtering.
    Returns flags and initial priority score.
    """
    flags = {
        "is_spam": False,
        "is_internal": False,
        "is_security": False,
        "is_legal": False,
        "is_compliance": False,
        "urgency_hint": "low",
        "priority_score": 0.0,
    }
    
    content = f"{subject} {body}".lower()
    
    # Spam detection
    for pattern in SPAM_PATTERNS:
        if re.search(pattern, content):
            flags["is_spam"] = True
            flags["priority_score"] = -100
            return flags
    
    # Blocklist domain check
    for domain in BLOCKLIST_DOMAINS:
        if domain in sender.lower():
            flags["is_spam"] = True
            flags["priority_score"] = -100
            return flags
    
    # Internal email detection
    for domain in INTERNAL_DOMAINS:
        if domain in sender.lower():
            flags["is_internal"] = True
            flags["priority_score"] = 10
            return flags
    
    # Security patterns
    for pattern in SECURITY_PATTERNS:
        if re.search(pattern, content):
            flags["is_security"] = True
            flags["urgency_hint"] = "critical"
            flags["priority_score"] = 1000
            return flags
    
    # Legal patterns
    for pattern in LEGAL_PATTERNS:
        if re.search(pattern, content):
            flags["is_legal"] = True
            flags["urgency_hint"] = "critical"
            flags["priority_score"] = 900
            return flags
    
    # Compliance patterns
    for pattern in COMPLIANCE_PATTERNS:
        if re.search(pattern, content):
            flags["is_compliance"] = True
            flags["urgency_hint"] = "high"
            flags["priority_score"] = 800
    
    # Urgency keyword scoring
    urgency_score = 0
    for urgency_level, keywords in URGENCY_KEYWORDS.items():
        for keyword in keywords:
            if re.search(rf"(?i){keyword}", content):
                if urgency_level == "critical":
                    urgency_score = max(urgency_score, 100)
                    flags["urgency_hint"] = "critical"
                elif urgency_level == "high":
                    urgency_score = max(urgency_score, 50)
                    if flags["urgency_hint"] != "critical":
                        flags["urgency_hint"] = "high"
                elif urgency_level == "medium":
                    urgency_score = max(urgency_score, 20)
                    if flags["urgency_hint"] not in ["critical", "high"]:
                        flags["urgency_hint"] = "medium"
    
    flags["priority_score"] += urgency_score
    
    # Churn risk indicators
    churn_indicators = [
        "cancel", "refund", "disappointed", "unhappy", "worst",
        "never.*again", "switching to", "competitor",
        "review", "trustpilot", "g2", "twitter", "post.*publicly"
    ]
    
    churn_count = 0
    for indicator in churn_indicators:
        if re.search(rf"(?i){indicator}", content):
            churn_count += 1
    
    if churn_count >= 2:
        flags["priority_score"] += 30
        if flags["urgency_hint"] == "low":
            flags["urgency_hint"] = "medium"
    
    return flags


def detect_duplicate_message(message_id: str, existing_ids: List[str]) -> bool:
    """Check if message_id already exists."""
    return message_id in existing_ids


def truncate_long_body(body: str, max_chars: int = 10000) -> tuple:
    """
    Truncate very long email bodies.
    Returns (truncated_body, is_truncated).
    """
    if len(body) <= max_chars:
        return body, False
    
    # Keep first and last 5000 chars
    chunk_size = 5000
    truncated = f"{body[:chunk_size]}\n\n[... TRUNCATED {len(body) - 2*chunk_size} characters ...]\n\n{body[-chunk_size:]}"
    return truncated, True
