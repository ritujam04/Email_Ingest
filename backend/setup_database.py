"""
Setup database and enable pgvector extension.
Run this BEFORE seeding the knowledge base.
"""

import psycopg2
import sys

def setup_database():
    """Create database and enable pgvector extension."""
    
    print("Setting up PostgreSQL database...")
    
    try:
        # Connect to PostgreSQL (to postgres database first)
        conn = psycopg2.connect(
            host="localhost",
            port=5432,
            user="postgres",
            password="password",
            database="postgres"
        )
        conn.autocommit = True
        cursor = conn.cursor()
        
        # Check if database exists
        cursor.execute("SELECT 1 FROM pg_database WHERE datname='senai_crm'")
        exists = cursor.fetchone()
        
        if not exists:
            print("Creating database 'senai_crm'...")
            cursor.execute("CREATE DATABASE senai_crm")
            print("✓ Database created")
        else:
            print("✓ Database 'senai_crm' already exists")
        
        cursor.close()
        conn.close()
        
        # Now connect to senai_crm database to enable extension
        conn = psycopg2.connect(
            host="localhost",
            port=5432,
            user="postgres",
            password="password",
            database="senai_crm"
        )
        conn.autocommit = True
        cursor = conn.cursor()
        
        # Enable pgvector extension
        print("Enabling pgvector extension...")
        cursor.execute("CREATE EXTENSION IF NOT EXISTS vector")
        print("✓ pgvector extension enabled")
        
        # Verify extension
        cursor.execute("SELECT extname FROM pg_extension WHERE extname='vector'")
        if cursor.fetchone():
            print("✓ pgvector extension verified")
        else:
            print("✗ pgvector extension not found")
            return False
        
        cursor.close()
        conn.close()
        
        print("\n" + "="*50)
        print("Database setup complete!")
        print("="*50)
        print("\nYou can now run:")
        print("  python db\\seed_kb.py --kb-dir ..\\knowledge_base\\")
        
        return True
        
    except psycopg2.OperationalError as e:
        print(f"\n✗ Error connecting to PostgreSQL: {e}")
        print("\nMake sure:")
        print("  1. Docker is running")
        print("  2. PostgreSQL container is started: docker-compose up -d")
        print("  3. Wait 30 seconds after starting Docker")
        return False
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        return False


if __name__ == "__main__":
    success = setup_database()
    sys.exit(0 if success else 1)
