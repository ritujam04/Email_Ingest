"""
Load emails from email-data-advanced.json into the database.
This is a direct database loader (not via API) to populate initial data.
"""
import asyncio
import json
import sys
from pathlib import Path
from datetime import datetime
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import select
import os

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from db.models import Base, Email, Contact, Thread
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://postgres:password@localhost:5432/senai_crm")

async def create_tables():
    """Create all tables if they don't exist."""
    engine = create_async_engine(DATABASE_URL, echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    await engine.dispose()
    print("✓ Tables created/verified")

async def load_emails_from_json(json_file: str):
    """Load emails from JSON file into database."""
    
    # Read JSON file
    json_path = Path(json_file)
    if not json_path.exists():
        print(f"✗ Error: File {json_file} not found")
        return False
    
    with open(json_path, 'r', encoding='utf-8') as f:
        emails_data = json.load(f)
    
    print(f"Found {len(emails_data)} emails in {json_file}")
    
    # Create database session
    engine = create_async_engine(DATABASE_URL, echo=False)
    AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with AsyncSessionLocal() as db:
        loaded_count = 0
        skipped_count = 0
        
        for email_data in emails_data:
            try:
                # Check if email already exists
                result = await db.execute(
                    select(Email).where(Email.message_id == email_data["message_id"])
                )
                existing = result.scalar_one_or_none()
                
                if existing:
                    skipped_count += 1
                    continue
                
                # Parse timestamp
                timestamp = datetime.fromisoformat(email_data["timestamp"].replace("Z", "+00:00"))
                
                # Create email record
                email = Email(
                    message_id=email_data["message_id"],
                    sender_email=email_data["sender"],
                    subject=email_data["subject"],
                    body=email_data["body"],
                    timestamp=timestamp,
                    thread_id=email_data["thread_id"],
                    status="pending",
                    is_spam=False,
                    is_internal=False
                )
                
                db.add(email)
                
                # Create or update contact
                contact_result = await db.execute(
                    select(Contact).where(Contact.email == email_data["sender"])
                )
                contact = contact_result.scalar_one_or_none()
                
                if not contact:
                    contact = Contact(
                        email=email_data["sender"],
                        total_emails=1,
                        last_email_at=timestamp
                    )
                    db.add(contact)
                else:
                    contact.total_emails += 1
                    contact.last_email_at = timestamp
                
                # Create or update thread
                thread_result = await db.execute(
                    select(Thread).where(Thread.thread_id == email_data["thread_id"])
                )
                thread = thread_result.scalar_one_or_none()
                
                if not thread:
                    thread = Thread(
                        thread_id=email_data["thread_id"],
                        contact_email=email_data["sender"],
                        subject=email_data["subject"],
                        last_activity=timestamp,
                        email_count=1,
                        status="open"
                    )
                    db.add(thread)
                else:
                    thread.email_count += 1
                    thread.last_activity = timestamp
                
                loaded_count += 1
                
                # Commit every 10 emails
                if loaded_count % 10 == 0:
                    await db.commit()
                    print(f"  Loaded {loaded_count} emails...")
                
            except Exception as e:
                print(f"✗ Error loading {email_data.get('message_id', 'unknown')}: {e}")
                continue
        
        # Final commit
        await db.commit()
        
        print(f"\n{'='*60}")
        print(f"✓ Loading complete!")
        print(f"  Loaded: {loaded_count} emails")
        print(f"  Skipped (duplicates): {skipped_count}")
        print(f"{'='*60}\n")
    
    await engine.dispose()
    return True

async def main():
    """Main function."""
    print("\n" + "="*60)
    print("Email Data Loader")
    print("="*60 + "\n")
    
    # Create tables first
    print("Step 1: Creating tables...")
    await create_tables()
    
    # Load emails
    print("\nStep 2: Loading emails from JSON...")
    json_file = Path(__file__).parent.parent / "email-data-advanced.json"
    success = await load_emails_from_json(str(json_file))
    
    if success:
        print("✓ All done! You can now access the dashboard.")
    else:
        print("✗ Loading failed. Check errors above.")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())
