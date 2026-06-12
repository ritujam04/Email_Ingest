"""
Reset the database by dropping all tables and recreating them.
WARNING: This will delete all existing data!
"""
import asyncio
import sys
from pathlib import Path
from sqlalchemy.ext.asyncio import create_async_engine
import os

sys.path.insert(0, str(Path(__file__).parent))

from db.models import Base
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://postgres:password@localhost:5432/senai_crm")

async def reset_database():
    """Drop all tables and recreate them."""
    print("\n" + "="*60)
    print("DATABASE RESET")
    print("="*60)
    print("\nWARNING: This will delete ALL data in the database!")
    print(f"Database: {DATABASE_URL}")
    
    confirm = input("\nType 'YES' to continue: ")
    if confirm != 'YES':
        print("Aborted.")
        return False
    
    engine = create_async_engine(DATABASE_URL, echo=False)
    
    try:
        print("\nDropping all tables...")
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.drop_all)
        print("✓ All tables dropped")
        
        print("\nCreating new tables...")
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        print("✓ All tables created")
        
        print("\n" + "="*60)
        print("Database reset complete!")
        print("="*60 + "\n")
        return True
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        return False
    finally:
        await engine.dispose()

if __name__ == "__main__":
    success = asyncio.run(reset_database())
    sys.exit(0 if success else 1)
