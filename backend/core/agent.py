import os
import json
from typing import Dict, List, Optional
from groq import Groq


class TriageAgent:
    """
    Autonomous email triage agent using ReAct (Reason + Act) pattern.
    
    Tools available:
    - search_knowledge_base: Search KB for policies
    - get_thread_history: Get full conversation thread
    - check_account_status: Check contact/account details
    - draft_reply: Generate draft email reply
    - escalate: Escalate to human team
    - flag_legal: Flag for legal review
    - flag_security: Flag for security team
    - create_ticket: Create support ticket
    - send_auto_reply: Send automated response (restricted)
    """
    
    MAX_STEPS = 6
    
    def __init__(self):
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY environment variable not set")
        self.client = Groq(api_key=api_key)
        self.model = "llama-3.3-70b-versatile"
    
    def _build_agent_prompt(
        self,
        email: Dict,
        classification: Dict,
        rag_context: str,
        thread_history: List[Dict],
        contact_info: Dict,
        web_intel: Optional[Dict] = None
    ) -> str:
        """Build ReAct agent prompt."""
        
        prompt = f"""You are an autonomous email triage agent for a B2B SaaS CRM platform. Your task is to analyze the email and execute the appropriate workflow.

# Email Context
<email>
From: {email['sender']}
Subject: {email['subject']}
Body: {email['body'][:1000]}...
</email>

# Classification
<classification>
Category: {classification['category']}
Urgency: {classification['urgency']}
Intent: {classification['intent']}
Sentiment: {classification['sentiment']} (score: {classification['sentiment_score']})
Confidence: {classification['confidence']}
Requires Human: {classification['requires_human']}
</classification>

# Knowledge Base Context
{rag_context}

# Thread History
<thread>
{"".join([f"[{m['timestamp']}] {m['sender_email']}: {m['subject']}\n" for m in thread_history[-3:]])}
</thread>

# Contact Information
<contact>
Email: {contact_info.get('email')}
Plan: {contact_info.get('plan', 'Unknown')}
Is VIP: {contact_info.get('is_vip', False)}
Is Enterprise: {contact_info.get('is_enterprise', False)}
Account Value: ${contact_info.get('account_value', 0)}/month
Churn Risk Score: {contact_info.get('churn_risk_score', 0.0)}
Average Sentiment: {contact_info.get('avg_sentiment', 0.0)}
Total Emails: {contact_info.get('total_emails', 0)}
</contact>

# Web Intelligence
{json.dumps(web_intel, indent=2) if web_intel else "No web intelligence available"}

# Your Tools
1. **search_knowledge_base(query: str)** - Search internal policies
2. **get_thread_history(thread_id: str)** - Get full thread
3. **check_account_status(email: str)** - Get account details
4. **draft_reply(email_id: int, reply_body: str, cited_sources: list)** - Generate reply draft
5. **escalate(email_id: int, team: str, priority: str, brief: str)** - Escalate to team
6. **flag_legal(email_id: int, reason: str)** - Flag for legal review
7. **flag_security(email_id: int, threat_type: str)** - Flag for security
8. **create_ticket(email_id: int, category: str, priority: str)** - Create support ticket
9. **send_auto_reply(draft_id: int)** - Send auto-reply (RESTRICTED - see rules)

# Critical Rules
1. **NEVER auto-reply to Critical urgency**
2. **NEVER auto-reply to Security, Legal, or Compliance categories**
3. **NEVER auto-reply if requires_human=True**
4. **NEVER auto-reply if sentiment_score < -0.5**
5. **NEVER auto-reply to VIP or Enterprise accounts without human approval**
6. **NEVER auto-reply if confidence < 0.70**
7. **ALWAYS escalate** if thread has 3+ unanswered emails from same sender
8. **ALWAYS flag_security** for ransomware, breach threats, suspicious logins
9. **ALWAYS flag_legal** for cease and desist, subpoenas, trademark issues
10. **ALWAYS cite KB sources** in draft replies

# Special Scenarios
- **GDPR requests**: flag_legal + auto-acknowledge 30-day timeline
- **Ransomware**: flag_security immediately, never reply
- **Churn risk** (3+ negative + no replies): escalate to customer success with retention brief
- **RFP/Large deals**: escalate to sales with deal tracking

# Response Format
Use the ReAct pattern. For each step, output:
{{
  "step": <number>,
  "thought": "<your reasoning>",
  "action": "<tool_name>",
  "action_input": <tool_arguments>,
  "observation": "<result from tool>",
  "next": "<next action or 'complete'>"
}}

Maximum {self.MAX_STEPS} steps. Think carefully about the best workflow.

Begin your reasoning now. Return ONLY valid JSON array of steps.
"""
        return prompt
    
    async def run(
        self,
        email: Dict,
        classification: Dict,
        rag_context: str,
        thread_history: List[Dict],
        contact_info: Dict,
        web_intel: Optional[Dict] = None,
        dry_run: bool = False
    ) -> Dict:
        """
        Execute agent workflow.
        
        Args:
            email: Email data
            classification: Classification results
            rag_context: RAG retrieved context
            thread_history: Thread history
            contact_info: Contact/account info
            web_intel: Web scraping results (optional)
            dry_run: If True, return plan without executing
        
        Returns:
            Dict with reasoning_log, actions, and result
        """
        prompt = self._build_agent_prompt(
            email, classification, rag_context, thread_history, contact_info, web_intel
        )
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=2048,
                temperature=0.0
            )
            
            content = response.choices[0].message.content
            
            # Extract JSON array of steps
            import re
            json_match = re.search(r'\[.*\]', content, re.DOTALL)
            if json_match:
                reasoning_log = json.loads(json_match.group(0))
            else:
                # Fallback: create a simple escalation
                reasoning_log = [{
                    "step": 1,
                    "thought": "Unable to parse agent response, escalating for human review",
                    "action": "escalate",
                    "action_input": {
                        "email_id": email.get('id'),
                        "team": "support",
                        "priority": "high",
                        "brief": "Agent failed to process. Requires human review."
                    },
                    "observation": "Escalation created",
                    "next": "complete"
                }]
            
            # Determine final action
            final_action = "escalate"  # Default safe action
            actions_taken = []
            
            for step in reasoning_log:
                action = step.get("action")
                if action:
                    actions_taken.append(action)
                
                # Determine final outcome
                if action in ["send_auto_reply"]:
                    final_action = "auto_reply"
                elif action in ["escalate", "flag_legal", "flag_security"]:
                    final_action = "escalate"
                elif action == "draft_reply":
                    final_action = "draft_created"
            
            result = {
                "reasoning_log": reasoning_log,
                "actions_taken": actions_taken,
                "final_action": final_action,
                "dry_run": dry_run,
                "steps_used": len(reasoning_log)
            }
            
            return result
            
        except Exception as e:
            # Error handling: always escalate on failure
            return {
                "reasoning_log": [{
                    "step": 1,
                    "thought": f"Agent error: {str(e)}",
                    "action": "escalate",
                    "action_input": {
                        "email_id": email.get('id'),
                        "team": "support",
                        "priority": "high",
                        "brief": f"Agent execution failed: {str(e)}"
                    },
                    "observation": "Error escalation",
                    "next": "complete"
                }],
                "actions_taken": ["escalate"],
                "final_action": "escalate",
                "dry_run": dry_run,
                "error": str(e)
            }
    
    def validate_auto_reply(
        self,
        classification: Dict,
        contact_info: Dict,
        thread_history: List[Dict]
    ) -> tuple:
        """
        Validate whether auto-reply is allowed.
        
        Returns (allowed: bool, reason: str)
        """
        # Rule 1: Never auto-reply to Critical
        if classification.get('urgency') == 'Critical':
            return False, "Critical urgency - requires human"
        
        # Rule 2: Never auto-reply to these categories
        forbidden_categories = ['Security', 'Legal', 'Compliance']
        if classification.get('category') in forbidden_categories:
            return False, f"Category {classification.get('category')} - requires human"
        
        # Rule 3: Check requires_human flag
        if classification.get('requires_human'):
            return False, "Classification flagged for human review"
        
        # Rule 4: Sentiment threshold
        if classification.get('sentiment_score', 0) < -0.5:
            return False, "Negative sentiment - requires human empathy"
        
        # Rule 5: VIP/Enterprise check
        if contact_info.get('is_vip') or contact_info.get('is_enterprise'):
            return False, "VIP/Enterprise account - requires human touch"
        
        # Rule 6: Confidence threshold
        if classification.get('confidence', 0) < 0.70:
            return False, "Low confidence - requires human review"
        
        # Rule 7: Unanswered emails threshold
        unanswered_count = sum(1 for email in thread_history if email.get('status') == 'pending')
        if unanswered_count >= 3:
            return False, f"{unanswered_count} unanswered emails - escalation required"
        
        return True, "Auto-reply allowed"
