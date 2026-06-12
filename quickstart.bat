@echo off
echo ============================================
echo SenAI CRM Intelligence Platform
echo Quick Start Script (Windows)
echo ============================================
echo.

:: Check if .env exists
if not exist "backend\.env" (
    echo [1/5] Creating .env file...
    copy .env.example backend\.env
    echo.
    echo IMPORTANT: Edit backend\.env and add your ANTHROPIC_API_KEY
    echo Press any key after you've added your API key...
    pause > nul
) else (
    echo [1/5] .env file exists ✓
)

echo.
echo [2/5] Starting Docker services...
docker-compose up -d
if errorlevel 1 (
    echo Error: Docker Compose failed. Make sure Docker is installed and running.
    pause
    exit /b 1
)

echo.
echo [3/5] Waiting for PostgreSQL to be ready...
timeout /t 10 /nobreak > nul

echo.
echo [4/5] Installing Python dependencies and seeding knowledge base...
cd backend
pip install -r ..\requirements.txt
python db\seed_kb.py --kb-dir ..\knowledge_base\

echo.
echo [5/5] Running email simulation...
cd scripts
python simulate.py --file ..\..\email-data-advanced.json --speed 1

echo.
echo ============================================
echo Setup Complete!
echo ============================================
echo.
echo Access the application at:
echo   Frontend: http://localhost:3000
echo   Backend API: http://localhost:8000
echo   API Docs: http://localhost:8000/docs
echo.
echo Press any key to exit...
pause > nul
