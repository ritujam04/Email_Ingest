"""
Seed knowledge base from markdown files.

Usage:
    python seed_kb.py --kb-dir ../knowledge_base/
"""

import os
import sys
import asyncio
import argparse
from pathlib import Path
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import select, text
from dotenv import load_dotenv

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models import Base, KnowledgeBase
from core.rag_pipeline import chunk_document, embed_text

load_dotenv()


async def seed_knowledge_base(kb_dir: str):
    """Seed knowledge base from markdown files."""
    
    DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://postgres:password@localhost:5432/senai_crm")
    engine = create_async_engine(DATABASE_URL, echo=False)
    AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    # Create tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    kb_path = Path(kb_dir)
    if not kb_path.exists():
        print(f"Error: Directory {kb_dir} does not exist")
        return
    
    total_chunks = 0
    
    async with AsyncSessionLocal() as db:
        # Clear existing KB
        await db.execute(text("DELETE FROM knowledge_base"))
        await db.commit()
        print("Cleared existing knowledge base")
        
        # Process each markdown file
        for md_file in sorted(kb_path.glob("*.md")):
            print(f"\n[{md_file.name}]")
            
            with open(md_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Chunk document
            chunks = chunk_document(content, chunk_size=400, overlap=50)
            print(f"  Created {len(chunks)} chunks")
            
            # Embed and store each chunk
            for chunk in chunks:
                embedding = embed_text(chunk["content"])
                
                kb_entry = KnowledgeBase(
                    source_file=md_file.name,
                    chunk_index=chunk["chunk_index"],
                    content=chunk["content"],
                    embedding=embedding,
                    char_count=chunk["char_count"],
                    token_count=chunk["token_count"]
                )
                
                db.add(kb_entry)
            
            await db.commit()
            print(f"  ✓ {len(chunks)} chunks embedded and stored")
            total_chunks += len(chunks)
        
        print(f"\n{'='*50}")
        print(f"Total: {total_chunks} chunks in vector store")
        print(f"{'='*50}")
    
    # Create HNSW index for fast vector search
    async with engine.begin() as conn:
        await conn.execute(text("""
            CREATE INDEX IF NOT EXISTS idx_embedding_hnsw 
            ON knowledge_base 
            USING hnsw (embedding vector_cosine_ops)
            WITH (m = 16, ef_construction = 64)
        """))
    
    print("\nHNSW index created for fast vector search")


def main():
    parser = argparse.ArgumentParser(description="Seed knowledge base from markdown files")
    parser.add_argument(
        "--kb-dir",
        type=str,
        default="../knowledge_base/",
        help="Path to knowledge base directory"
    )
    
    args = parser.parse_args()
    
    asyncio.run(seed_knowledge_base(args.kb_dir))


if __name__ == "__main__":
    main()
