import os
from fastapi import FastAPI, HTTPException, Depends, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional, Dict
from datetime import datetime
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from contextlib import asynccontextmanager
import json

from db.models import Base, Email, Contact, Thread, Draft, AuditLog, AgentJob
from core.heuristics import heuristic_filter, truncate_long_body
from core.classifier import EmailClassifier
from core.rag_pipeline import search_knowledge_base, format_rag_context
from core.agent import TriageAgent
from core.sentiment import update_sentiment_ema, calculate_churn_risk

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

# Database setup
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://postgres:password@localhost:5432/senai_crm")
engine = create_async_engine(DATABASE_URL, echo=False)
AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

# Initialize AI components (lazy loading)
_classifier = None
_agent = None

def get_classifier():
    global _classifier
    if _classifier is None:
        _classifier = EmailClassifier()
    return _classifier

def get_agent():
    global _agent
    if _agent is None:
        _agent = TriageAgent()
    return _agent

# FastAPI app
app = FastAPI(
    title="SenAI CRM Intelligence Platform",
    description="AI-powered autonomous email triage and CRM operations",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001", "http://localhost:5173", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dependency
async def get_db():
    async with AsyncSessionLocal() as session:
        yield session


# --- Pydantic Models ---

class EmailIngest(BaseModel):
    message_id: str
    sender: str
    subject: str
    body: str
    timestamp: datetime
    thread_id: str


class IngestResponse(BaseModel):
    job_id: str
    status: str
    message: str


class EmailResponse(BaseModel):
    id: int
    message_id: str
    sender_email: str
    subject: str
    body: str
    category: Optional[str]
    urgency: Optional[str]
    sentiment: Optional[str]
    status: str
    created_at: datetime


class DashboardStats(BaseModel):
    pending: int
    processing: int
    replied: int
    escalated: int
    critical: int
    spam: int
    total: int


# --- API Endpoints ---

@app.get("/")
async def root():
    return {
        "service": "SenAI CRM Intelligence Platform",
        "version": "1.0.0",
        "status": "operational"
    }


@app.post("/api/ingest", response_model=IngestResponse)
async def ingest_email(email: EmailIngest, db: AsyncSession = Depends(get_db)):
    """
    Ingest new email for processing.
    
    Flow:
    1. Validate schema
    2. Check for duplicate message_id
    3. Apply heuristic pre-filter
    4. Create database record
    5. Queue for async processing
    """
    # Check for duplicate
    from sqlalchemy import select
    existing = await db.execute(
        select(Email).where(Email.message_id == email.message_id)
    )
    existing_email = existing.scalar_one_or_none()
    
    if existing_email:
        return IngestResponse(
            job_id=f"job_{existing_email.id}",
            status="duplicate",
            message=f"Message {email.message_id} already processed"
        )
    
    # Truncate long body
    body, is_truncated = truncate_long_body(email.body)
    
    # Heuristic filter (Layer 1)
    flags = heuristic_filter(email.sender, email.subject, body)
    
    # Create email record
    new_email = Email(
        message_id=email.message_id,
        sender_email=email.sender,
        subject=email.subject,
        body=body,
        timestamp=email.timestamp,
        thread_id=email.thread_id,
        heuristic_flags=flags,
        is_spam=flags.get('is_spam', False),
        is_internal=flags.get('is_internal', False),
        status="pending" if not flags.get('is_spam') else "spam"
    )
    
    db.add(new_email)
    await db.commit()
    await db.refresh(new_email)
    
    # Create or update thread
    thread = await db.execute(
        select(Thread).where(Thread.thread_id == email.thread_id)
    )
    thread_obj = thread.scalar_one_or_none()
    
    if not thread_obj:
        thread_obj = Thread(
            thread_id=email.thread_id,
            contact_email=email.sender,
            subject=email.subject,
            last_activity=email.timestamp,
            email_count=1
        )
        db.add(thread_obj)
    else:
        thread_obj.email_count += 1
        thread_obj.last_activity = email.timestamp
    
    await db.commit()
    
    # Create or update contact
    contact = await db.execute(
        select(Contact).where(Contact.email == email.sender)
    )
    contact_obj = contact.scalar_one_or_none()
    
    if not contact_obj:
        contact_obj = Contact(
            email=email.sender,
            total_emails=1,
            last_email_at=email.timestamp
        )
        db.add(contact_obj)
    else:
        contact_obj.total_emails += 1
        contact_obj.last_email_at = email.timestamp
    
    await db.commit()
    
    # Queue for async processing (in production, this would be Celery)
    # For now, process synchronously with error handling
    if not flags.get('is_spam'):
        try:
            await process_email(new_email.id, db)
        except Exception as e:
            print(f"Error processing email {new_email.id}: {str(e)}")
            # Update email status to error but don't crash
            email_result = await db.execute(
                select(Email).where(Email.id == new_email.id)
            )
            error_email = email_result.scalar_one_or_none()
            if error_email:
                error_email.status = "error"
                error_email.agent_reasoning_log = f"Processing error: {str(e)}"
                await db.commit()
    
    return IngestResponse(
        job_id=f"job_{new_email.id}",
        status="queued",
        message=f"Email {email.message_id} queued for processing"
    )


async def process_email(email_id: int, db: AsyncSession):
    """
    Main email processing pipeline.
    
    1. RAG retrieval
    2. LLM classification
    3. Sentiment tracking
    4. Agent workflow
    """
    from sqlalchemy import select
    
    try:
        # Fetch email
        result = await db.execute(select(Email).where(Email.id == email_id))
        email = result.scalar_one_or_none()
        
        if not email:
            print(f"Email {email_id} not found")
            return
        
        print(f"Processing email {email_id}: {email.subject}")
        email.status = "processing"
        await db.commit()
        
        # Get thread history
        thread_result = await db.execute(
            select(Email).where(Email.thread_id == email.thread_id).order_by(Email.timestamp)
        )
        thread_emails = thread_result.scalars().all()
        
        thread_history = [
            {
                "id": e.id,
                "sender_email": e.sender_email,
                "subject": e.subject,
                "body": e.body[:500],
                "timestamp": e.timestamp.isoformat(),
                "status": e.status
            }
            for e in thread_emails
        ]
        
        # RAG retrieval
        print(f"Running RAG retrieval for email {email_id}")
        query = f"{email.subject} {email.body[:500]}"
        rag_result = await search_knowledge_base(query, db, top_k=3)
        rag_context = rag_result["formatted_context"]
        email.rag_chunks = rag_result["chunks"]
        
        # LLM Classification (Layer 2)
        print(f"Classifying email {email_id} with Groq")
        classifier = get_classifier()
        classification = await classifier.classify(
            email={
                "sender": email.sender_email,
                "subject": email.subject,
                "body": email.body,
                "timestamp": email.timestamp.isoformat()
            },
            thread_history=thread_history,
            rag_context=rag_context,
            heuristic_flags=email.heuristic_flags or {}
        )
        
        print(f"Classification result: {classification.category}, {classification.urgency}")
        
        # Update email with classification
        email.category = classification.category
        email.urgency = classification.urgency
        email.intent = classification.intent
        email.sentiment = classification.sentiment
        email.sentiment_score = classification.sentiment_score
        email.confidence = classification.confidence
        email.requires_human = classification.requires_human
        
        # Update contact sentiment
        contact_result = await db.execute(
            select(Contact).where(Contact.email == email.sender_email)
        )
        contact = contact_result.scalar_one_or_none()
        
        if contact:
            # Update EMA
            new_avg = update_sentiment_ema(
                contact.avg_sentiment or 0.0,
                classification.sentiment_score
            )
            contact.avg_sentiment = new_avg
            
            # Update history
            history = contact.sentiment_history or []
            history.append(classification.sentiment_score)
            contact.sentiment_history = history[-20:]  # Keep last 20
            
            # Calculate churn risk
            unanswered = sum(1 for e in thread_emails if e.status == 'pending')
            contact.churn_risk_score = calculate_churn_risk(history, unanswered)
        
        # Run agent workflow
        print(f"Running agent workflow for email {email_id}")
        agent = get_agent()
        agent_result = await agent.run(
            email={
                "id": email.id,
                "sender": email.sender_email,
                "subject": email.subject,
                "body": email.body
            },
            classification=classification.dict(),
            rag_context=rag_context,
            thread_history=thread_history,
            contact_info={
                "email": contact.email if contact else email.sender_email,
                "plan": contact.plan if contact else "Unknown",
                "is_vip": contact.is_vip if contact else False,
                "is_enterprise": contact.is_enterprise if contact else False,
                "account_value": contact.account_value if contact else 0,
                "churn_risk_score": contact.churn_risk_score if contact else 0,
                "avg_sentiment": contact.avg_sentiment if contact else 0,
                "total_emails": contact.total_emails if contact else 0
            },
            web_intel=email.web_intel,
            dry_run=False
        )
        
        email.agent_reasoning_log = agent_result["reasoning_log"]
        email.agent_action = agent_result["final_action"]
        
        # Update status based on agent action
        if agent_result["final_action"] == "auto_reply":
            email.status = "replied"
        elif agent_result["final_action"] == "escalate":
            email.status = "escalated"
        else:
            email.status = "pending_human"
        
        print(f"Email {email_id} processed successfully: {email.status}")
        await db.commit()
        
    except Exception as e:
        print(f"ERROR processing email {email_id}: {str(e)}")
        import traceback
        traceback.print_exc()
        # Mark email as error
        try:
            result = await db.execute(select(Email).where(Email.id == email_id))
            email = result.scalar_one_or_none()
            if email:
                email.status = "error"
                email.agent_reasoning_log = f"Processing error: {str(e)}"
                await db.commit()
        except:
            pass
        raise


@app.get("/dashboard/stats", response_model=DashboardStats)
async def get_dashboard_stats(db: AsyncSession = Depends(get_db)):
    """Get dashboard statistics."""
    from sqlalchemy import select, func
    
    total = await db.execute(select(func.count(Email.id)))
    total_count = total.scalar()
    
    pending = await db.execute(select(func.count(Email.id)).where(Email.status == "pending"))
    pending_count = pending.scalar()
    
    processing = await db.execute(select(func.count(Email.id)).where(Email.status == "processing"))
    processing_count = processing.scalar()
    
    replied = await db.execute(select(func.count(Email.id)).where(Email.status == "replied"))
    replied_count = replied.scalar()
    
    escalated = await db.execute(select(func.count(Email.id)).where(Email.status == "escalated"))
    escalated_count = escalated.scalar()
    
    critical = await db.execute(select(func.count(Email.id)).where(Email.urgency == "Critical"))
    critical_count = critical.scalar()
    
    spam = await db.execute(select(func.count(Email.id)).where(Email.is_spam == True))
    spam_count = spam.scalar()
    
    return DashboardStats(
        pending=pending_count,
        processing=processing_count,
        replied=replied_count,
        escalated=escalated_count,
        critical=critical_count,
        spam=spam_count,
        total=total_count
    )


@app.get("/emails", response_model=List[EmailResponse])
async def get_emails(
    status: Optional[str] = None,
    limit: int = 50,
    db: AsyncSession = Depends(get_db)
):
    """Get emails with optional filtering."""
    from sqlalchemy import select
    
    query = select(Email).order_by(Email.timestamp.desc()).limit(limit)
    
    if status:
        query = query.where(Email.status == status)
    
    result = await db.execute(query)
    emails = result.scalars().all()
    
    return [
        EmailResponse(
            id=e.id,
            message_id=e.message_id,
            sender_email=e.sender_email,
            subject=e.subject,
            body=e.body[:200],
            category=e.category,
            urgency=e.urgency,
            sentiment=e.sentiment,
            status=e.status,
            created_at=e.created_at
        )
        for e in emails
    ]


@app.get("/emails/{email_id}")
async def get_email_detail(email_id: int, db: AsyncSession = Depends(get_db)):
    """Get full email details including agent reasoning."""
    from sqlalchemy import select
    
    result = await db.execute(select(Email).where(Email.id == email_id))
    email = result.scalar_one_or_none()
    
    if not email:
        raise HTTPException(status_code=404, detail="Email not found")
    
    return {
        "id": email.id,
        "message_id": email.message_id,
        "sender_email": email.sender_email,
        "subject": email.subject,
        "body": email.body,
        "timestamp": email.timestamp,
        "thread_id": email.thread_id,
        "category": email.category,
        "urgency": email.urgency,
        "intent": email.intent,
        "sentiment": email.sentiment,
        "sentiment_score": email.sentiment_score,
        "confidence": email.confidence,
        "requires_human": email.requires_human,
        "heuristic_flags": email.heuristic_flags,
        "rag_chunks": email.rag_chunks,
        "agent_reasoning_log": email.agent_reasoning_log,
        "agent_action": email.agent_action,
        "draft_reply": email.draft_reply,
        "status": email.status,
        "created_at": email.created_at
    }


@app.get("/threads/{thread_id}")
async def get_thread(thread_id: str, db: AsyncSession = Depends(get_db)):
    """Get full thread with all emails."""
    from sqlalchemy import select
    
    result = await db.execute(
        select(Email).where(Email.thread_id == thread_id).order_by(Email.timestamp)
    )
    emails = result.scalars().all()
    
    if not emails:
        raise HTTPException(status_code=404, detail="Thread not found")
    
    return {
        "thread_id": thread_id,
        "email_count": len(emails),
        "emails": [
            {
                "id": e.id,
                "sender_email": e.sender_email,
                "subject": e.subject,
                "body": e.body,
                "timestamp": e.timestamp,
                "category": e.category,
                "urgency": e.urgency,
                "sentiment": e.sentiment,
                "status": e.status
            }
            for e in emails
        ]
    }


@app.get("/rag/search")
async def rag_search_debug(q: str, db: AsyncSession = Depends(get_db)):
    """Debug endpoint for RAG search."""
    result = await search_knowledge_base(q, db, top_k=3)
    return result


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
