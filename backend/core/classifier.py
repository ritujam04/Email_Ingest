import os
import json
import re
from typing import Dict, List, Optional
from groq import Groq
from pydantic import BaseModel, Field, ValidationError


class EmailClassification(BaseModel):
    """Structured output schema for email classification."""
    category: str = Field(..., description="Primary category: Pricing, Technical, Complaint, Billing, Feature Request, Security, Legal, Compliance, Partnership, General, Internal, Spam")
    urgency: str = Field(..., description="Urgency level: Critical, High, Medium, Low")
    intent: str = Field(..., description="Primary intent: Question, Request, Complaint, Escalation, Information, Threat")
    sentiment: str = Field(..., description="Sentiment: Positive, Neutral, Negative, Mixed")
    sentiment_score: float = Field(..., description="Numerical sentiment: -1.0 to 1.0")
    confidence: float = Field(..., description="Classification confidence: 0.0 to 1.0")
    key_entities: List[str] = Field(default_factory=list, description="Extracted entities: account_id, product names, dollar amounts, dates")
    requires_human: bool = Field(..., description="Whether human review is required")
    reasoning: str = Field(..., description="Brief explanation of classification")


class EmailClassifier:
    """Layer 2: LLM-based email classification using Groq."""
    
    def __init__(self):
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY environment variable not set")
        self.client = Groq(api_key=api_key)
        self.model = "llama-3.3-70b-versatile"  # Fast and capable model
    
    def _build_prompt(
        self,
        email: Dict,
        thread_history: List[Dict],
        rag_context: str,
        heuristic_flags: Dict
    ) -> str:
        """Build classification prompt with all context."""
        
        # Format thread history
        thread_context = ""
        if thread_history:
            thread_context = "\n<thread_history>\n"
            for msg in thread_history[-5:]:  # Last 5 emails
                thread_context += f"[{msg.get('timestamp')}] {msg.get('sender_email')}: {msg.get('subject')}\n"
                thread_context += f"{msg.get('body')[:200]}...\n\n"
            thread_context += "</thread_history>\n"
        
        # Heuristic hints
        heuristic_context = f"""
<heuristic_flags>
Spam: {heuristic_flags.get('is_spam', False)}
Security: {heuristic_flags.get('is_security', False)}
Legal: {heuristic_flags.get('is_legal', False)}
Compliance: {heuristic_flags.get('is_compliance', False)}
Urgency Hint: {heuristic_flags.get('urgency_hint', 'low')}
</heuristic_flags>
"""
        
        prompt = f"""You are an expert email triage system for a B2B SaaS CRM platform. Your task is to classify incoming customer support emails with high accuracy.

{heuristic_context}

{thread_context}

{rag_context}

<current_email>
From: {email['sender']}
Subject: {email['subject']}
Timestamp: {email['timestamp']}

Body:
{email['body']}
</current_email>

Classify this email according to the following schema:

**Category** (choose ONE):
- Pricing: Questions about plans, discounts, billing rates
- Technical: API issues, integration problems, bugs
- Complaint: Dissatisfaction, service issues, refund demands
- Billing: Invoice questions, payment failures, charges
- Feature Request: New features, improvements
- Security: Breach alerts, suspicious activity, ransomware
- Legal: Cease and desist, subpoenas, trademark issues
- Compliance: GDPR, HIPAA, data deletion requests
- Partnership: Business development, integrations, RFPs
- General: Generic inquiries
- Internal: Company internal emails
- Spam: Unsolicited marketing, scams

**Urgency** (choose ONE):
- Critical: Production down, security breach, legal threat, ransomware, data loss
- High: Major feature broken, customer at churn risk, urgent compliance deadline
- Medium: Minor issue with workaround, billing question, feature request
- Low: General inquiry, informational, newsletter

**Intent** (choose ONE):
- Question: Seeking information
- Request: Asking for action (refund, feature, access)
- Complaint: Expressing dissatisfaction
- Escalation: Following up on unresolved issue
- Information: Providing information (not requesting)
- Threat: Legal or reputational threat

**Sentiment**: Positive, Neutral, Negative, Mixed
**Sentiment Score**: -1.0 (very negative) to 1.0 (very positive)

**Confidence**: 0.0 to 1.0 (how confident you are in this classification)

**Key Entities**: Extract important entities like account IDs, dollar amounts, dates, product names

**Requires Human**: True if:
- Urgency is Critical
- Category is Security, Legal, or Compliance
- Sentiment score < -0.5
- Confidence < 0.70
- Conflicting signals (e.g., positive sentiment but refund demand)

**Reasoning**: Brief explanation of your classification (1-2 sentences)

IMPORTANT RULES:
1. If heuristic_flags indicate spam/security/legal, weight those heavily
2. Thread history provides context - use it to understand recurring issues
3. RAG context provides policy information - cite it if relevant
4. When signals conflict (positive tone + refund demand), classify by INTENT not sentiment, set sentiment=Mixed, and lower confidence
5. Enterprise accounts (sender domain in fortune500 or >$2k/month value) should be flagged for human review
6. Never auto-reply to Critical urgency or Security/Legal/Compliance categories

Return ONLY a valid JSON object matching this schema:
{{
  "category": "string",
  "urgency": "string",
  "intent": "string",
  "sentiment": "string",
  "sentiment_score": float,
  "confidence": float,
  "key_entities": ["string"],
  "requires_human": boolean,
  "reasoning": "string"
}}
"""
        return prompt
    
    async def classify(
        self,
        email: Dict,
        thread_history: List[Dict],
        rag_context: str,
        heuristic_flags: Dict
    ) -> EmailClassification:
        """
        Classify email using Claude with structured output.
        
        Returns EmailClassification or raises ValidationError.
        """
        prompt = self._build_prompt(email, thread_history, rag_context, heuristic_flags)
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1024,
                temperature=0.0  # Deterministic for classification
            )
            
            # Extract JSON from response
            content = response.choices[0].message.content
            
            # Try to extract JSON from markdown code blocks or raw JSON
            json_match = re.search(r'```json\s*(\{.*?\})\s*```', content, re.DOTALL)
            if json_match:
                json_str = json_match.group(1)
            else:
                # Try to find raw JSON
                json_match = re.search(r'\{.*\}', content, re.DOTALL)
                if json_match:
                    json_str = json_match.group(0)
                else:
                    raise ValueError("No JSON found in response")
            
            # Parse and validate
            classification_dict = json.loads(json_str)
            classification = EmailClassification(**classification_dict)
            
            return classification
            
        except (json.JSONDecodeError, ValidationError) as e:
            # If parsing fails, return low-confidence classification requiring human review
            return EmailClassification(
                category="General",
                urgency="Medium",
                intent="Question",
                sentiment="Neutral",
                sentiment_score=0.0,
                confidence=0.0,
                key_entities=[],
                requires_human=True,
                reasoning=f"Classification failed: {str(e)}. Requires human review."
            )
        except Exception as e:
            # Any other error
            return EmailClassification(
                category="General",
                urgency="Medium",
                intent="Question",
                sentiment="Neutral",
                sentiment_score=0.0,
                confidence=0.0,
                key_entities=[],
                requires_human=True,
                reasoning=f"Error during classification: {str(e)}"
            )
