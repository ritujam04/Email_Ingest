from sqlalchemy import Column, Integer, String, Text, DateTime, Float, Boolean, ForeignKey, Index, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import JSONB
from datetime import datetime
from pgvector.sqlalchemy import Vector

Base = declarative_base()

class Email(Base):
    __tablename__ = "emails"
    
    id = Column(Integer, primary_key=True, index=True)
    message_id = Column(String, unique=True, nullable=False, index=True)
    sender_email = Column(String, nullable=False, index=True)
    subject = Column(String, nullable=False)
    body = Column(Text, nullable=False)
    timestamp = Column(DateTime(timezone=True), nullable=False)
    thread_id = Column(String, nullable=False, index=True)
    
    # Classification results
    category = Column(String)
    urgency = Column(String)
    intent = Column(String)
    sentiment = Column(String)
    sentiment_score = Column(Float)
    confidence = Column(Float)
    
    # Processing metadata
    heuristic_flags = Column(JSONB)  # spam, security, internal
    requires_human = Column(Boolean, default=False)
    is_spam = Column(Boolean, default=False)
    is_internal = Column(Boolean, default=False)
    
    # RAG context
    rag_chunks = Column(JSONB)  # Retrieved KB chunks
    web_intel = Column(JSONB)  # Web scraping results
    
    # Agent actions
    agent_action = Column(String)  # auto_reply, escalate, flag_legal, etc.
    agent_reasoning_log = Column(JSONB)  # ReAct steps
    draft_reply = Column(Text)
    
    # Status
    status = Column(String, default="pending")  # pending, processing, replied, escalated
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)
    updated_at = Column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    contact_id = Column(Integer, ForeignKey("contacts.id"))
    contact = relationship("Contact", back_populates="emails")
    
    __table_args__ = (
        Index('idx_sender_timestamp', 'sender_email', 'timestamp'),
        Index('idx_thread_timestamp', 'thread_id', 'timestamp'),
        Index('idx_status_urgency', 'status', 'urgency'),
    )

class Contact(Base):
    __tablename__ = "contacts"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, nullable=False, index=True)
    name = Column(String)
    company = Column(String)
    
    # Sentiment tracking
    sentiment_history = Column(JSONB, default=list)  # List of sentiment scores
    avg_sentiment = Column(Float, default=0.0)
    churn_risk_score = Column(Float, default=0.0)
    
    # Classification
    is_vip = Column(Boolean, default=False)
    is_enterprise = Column(Boolean, default=False)
    is_blocked = Column(Boolean, default=False)
    account_value = Column(Float)  # Monthly value
    plan = Column(String)  # Starter, Standard, Pro, Enterprise
    
    # Metadata
    total_emails = Column(Integer, default=0)
    last_email_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)
    updated_at = Column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    emails = relationship("Email", back_populates="contact")

class Thread(Base):
    __tablename__ = "threads"
    
    id = Column(Integer, primary_key=True, index=True)
    thread_id = Column(String, unique=True, nullable=False, index=True)
    contact_email = Column(String, nullable=False)
    subject = Column(String)
    
    # Status
    status = Column(String, default="open")  # open, replied, closed, escalated
    email_count = Column(Integer, default=0)
    last_activity = Column(DateTime(timezone=True))
    
    # Flags
    has_escalation = Column(Boolean, default=False)
    has_auto_reply = Column(Boolean, default=False)
    requires_human = Column(Boolean, default=False)
    
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)
    updated_at = Column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow)

class KnowledgeBase(Base):
    __tablename__ = "knowledge_base"
    
    id = Column(Integer, primary_key=True, index=True)
    source_file = Column(String, nullable=False)
    chunk_index = Column(Integer, nullable=False)
    content = Column(Text, nullable=False)
    embedding = Column(Vector(384))  # 384-dim for all-MiniLM-L6-v2
    
    # Metadata
    char_count = Column(Integer)
    token_count = Column(Integer)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)
    
    __table_args__ = (
        Index('idx_source_chunk', 'source_file', 'chunk_index'),
    )

class AuditLog(Base):
    __tablename__ = "audit_log"
    
    id = Column(Integer, primary_key=True, index=True)
    entity_type = Column(String, nullable=False)  # email, contact, thread, draft
    entity_id = Column(Integer, nullable=False)
    action = Column(String, nullable=False)  # created, updated, approved, rejected
    
    # Changes
    old_value = Column(JSONB)
    new_value = Column(JSONB)
    diff = Column(JSONB)  # JSON delta
    
    # Actor
    actor = Column(String, default="system")  # system, agent, user:{id}
    
    # Metadata
    timestamp = Column(DateTime(timezone=True), default=datetime.utcnow)
    extra_metadata = Column(JSONB)  # Renamed from 'metadata' to avoid SQLAlchemy conflict
    
    __table_args__ = (
        Index('idx_entity_lookup', 'entity_type', 'entity_id'),
        Index('idx_timestamp', 'timestamp'),
    )

class Draft(Base):
    __tablename__ = "drafts"
    
    id = Column(Integer, primary_key=True, index=True)
    email_id = Column(Integer, ForeignKey("emails.id"), nullable=False)
    
    # Draft content
    reply_body = Column(Text, nullable=False)
    cited_sources = Column(JSONB)  # KB chunks cited
    
    # Status
    status = Column(String, default="pending")  # pending, approved, rejected, sent
    confidence = Column(Float)
    
    # Human review
    reviewed_by = Column(String)
    reviewed_at = Column(DateTime(timezone=True))
    review_notes = Column(Text)
    
    # Metadata
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)
    updated_at = Column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    email = relationship("Email")

class WebIntelligence(Base):
    __tablename__ = "web_intelligence"
    
    id = Column(Integer, primary_key=True, index=True)
    source = Column(String, nullable=False)  # g2, trustpilot, twitter
    
    # Scraped data
    rating = Column(Float)
    review_count = Column(Integer)
    recent_reviews = Column(JSONB)  # Last 5 reviews
    sentiment = Column(String)
    
    # Cache control
    cached_at = Column(DateTime(timezone=True), default=datetime.utcnow)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    
    __table_args__ = (
        Index('idx_source_expires', 'source', 'expires_at'),
    )

class AgentJob(Base):
    __tablename__ = "agent_jobs"
    
    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(String, unique=True, nullable=False, index=True)
    email_id = Column(Integer, ForeignKey("emails.id"), nullable=False)
    
    # Status
    status = Column(String, default="queued")  # queued, processing, completed, failed
    result = Column(JSONB)
    error = Column(Text)
    
    # Timing
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)
    started_at = Column(DateTime(timezone=True))
    completed_at = Column(DateTime(timezone=True))
    
    # Relationships
    email = relationship("Email")
