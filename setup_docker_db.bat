@echo off
echo Setting up PostgreSQL with pgvector in Docker...
echo.

echo [1/3] Creating database...
docker exec -it senai_postgres psql -U postgres -c "CREATE DATABASE senai_crm;" 2>nul
if errorlevel 1 (
    echo Database already exists or error occurred
) else (
    echo Done!
)
echo.

echo [2/3] Enabling pgvector extension...
docker exec -it senai_postgres psql -U postgres -d senai_crm -c "CREATE EXTENSION IF NOT EXISTS vector;"
if errorlevel 1 (
    echo Error enabling pgvector!
    pause
    exit /b 1
)
echo Done!
echo.

echo [3/3] Verifying pgvector...
docker exec -it senai_postgres psql -U postgres -d senai_crm -c "SELECT extname FROM pg_extension WHERE extname='vector';"
echo.

echo ============================================
echo Setup complete!
echo ============================================
echo.
echo You can now run:
echo   python db\seed_kb.py --kb-dir ..\knowledge_base\
echo.
pause
