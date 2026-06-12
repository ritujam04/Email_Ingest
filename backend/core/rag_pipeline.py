import os
from typing import List, Dict, Tuple
from sentence_transformers import SentenceTransformer
import asyncpg
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
import re

# Initialize embedding model (loaded once)
_embedding_model = None

def get_embedding_model():
    """Lazy load embedding model."""
    global _embedding_model
    if _embedding_model is None:
        model_name = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
        _embedding_model = SentenceTransformer(model_name)
    return _embedding_model


def chunk_document(content: str, chunk_size: int = 400, overlap: int = 50) -> List[Dict]:
    """
    Chunk document into overlapping segments.
    
    Args:
        content: Document text
        chunk_size: Target tokens per chunk (approximate by words)
        overlap: Overlap tokens between chunks
    
    Returns:
        List of chunk dicts with content and metadata
    """
    # Simple word-based chunking (approximation)
    words = content.split()
    chunks = []
    
    i = 0
    chunk_index = 0
    while i < len(words):
        end = min(i + chunk_size, len(words))
        chunk_words = words[i:end]
        chunk_text = " ".join(chunk_words)
        
        chunks.append({
            "content": chunk_text,
            "chunk_index": chunk_index,
            "char_count": len(chunk_text),
            "token_count": len(chunk_words),
        })
        
        chunk_index += 1
        i += chunk_size - overlap  # Overlap
    
    return chunks


def embed_text(text: str) -> List[float]:
    """Generate embedding for text."""
    model = get_embedding_model()
    embedding = model.encode(text, convert_to_numpy=True)
    return embedding.tolist()


async def retrieve_relevant_chunks(
    query: str,
    db: AsyncSession,
    top_k: int = 3
) -> List[Dict]:
    """
    Retrieve top-k most relevant KB chunks using cosine similarity.
    
    Args:
        query: Search query
        db: Database session
        top_k: Number of chunks to retrieve
    
    Returns:
        List of chunks with similarity scores
    """
    # Generate query embedding
    query_embedding = embed_text(query)
    
    # pgvector cosine similarity search
    query_sql = text("""
        SELECT 
            id,
            source_file,
            chunk_index,
            content,
            1 - (embedding <=> :query_embedding) as similarity
        FROM knowledge_base
        ORDER BY embedding <=> :query_embedding
        LIMIT :top_k
    """)
    
    result = await db.execute(
        query_sql,
        {
            "query_embedding": str(query_embedding),
            "top_k": top_k
        }
    )
    
    chunks = []
    for row in result:
        chunks.append({
            "id": row.id,
            "source_file": row.source_file,
            "chunk_index": row.chunk_index,
            "content": row.content,
            "similarity": float(row.similarity),
        })
    
    return chunks


def format_rag_context(chunks: List[Dict]) -> str:
    """Format retrieved chunks for LLM prompt."""
    if not chunks:
        return "<policy_context>No relevant policy documents found.</policy_context>"
    
    context_parts = ["<policy_context>"]
    for chunk in chunks:
        source = chunk["source_file"].replace(".md", "")
        context_parts.append(f"\n<source name=\"{source}\" similarity=\"{chunk['similarity']:.3f}\">")
        context_parts.append(chunk["content"])
        context_parts.append("</source>")
    context_parts.append("\n</policy_context>")
    
    return "\n".join(context_parts)


async def search_knowledge_base(query: str, db: AsyncSession, top_k: int = 3) -> Dict:
    """
    Main RAG search function.
    
    Returns structured result with chunks and formatted context.
    """
    chunks = await retrieve_relevant_chunks(query, db, top_k)
    formatted_context = format_rag_context(chunks)
    
    return {
        "query": query,
        "chunks": chunks,
        "formatted_context": formatted_context,
        "num_chunks": len(chunks),
    }
