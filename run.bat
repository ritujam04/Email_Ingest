@echo off
echo ============================================
echo SenAI CRM Intelligence Platform
echo Powered by Groq (Llama 3.3 70B)
echo ============================================
echo.

echo [Step 1/6] Installing Python dependencies...
cd backend
pip install -q -r ..\requirements.txt
if errorlevel 1 (
    echo Error installing dependencies. Make sure Python is installed.
    pause
    exit /b 1
)
echo Done! ✓
echo.

cd ..

echo [Step 2/6] Starting Docker services (PostgreSQL + Redis)...
docker-compose up -d
if errorlevel 1 (
    echo Error: Docker failed. Make sure Docker Desktop is running.
    pause
    exit /b 1
)
echo Done! ✓
echo.

echo [Step 3/6] Waiting for database to be ready...
timeout /t 15 /nobreak > nul
echo Done! ✓
echo.

echo [Step 4/6] Seeding knowledge base (41 chunks)...
cd backend
python db\seed_kb.py --kb-dir ..\knowledge_base\
if errorlevel 1 (
    echo Error seeding knowledge base.
    pause
    exit /b 1
)
echo Done! ✓
echo.

echo [Step 5/6] Starting backend server...
start "SenAI Backend" cmd /k "cd /d %CD% && uvicorn main:app --reload --port 8000"
timeout /t 3 /nobreak > nul
echo Done! ✓
echo.

echo [Step 6/6] Starting frontend...
cd ..\frontend
start "SenAI Frontend" cmd /k "npm run dev"
timeout /t 3 /nobreak > nul
echo Done! ✓
echo.

echo ============================================
echo SenAI is starting up!
echo ============================================
echo.
echo Backend API:  http://localhost:8000
echo Frontend:     http://localhost:3000
echo API Docs:     http://localhost:8000/docs
echo.
echo Press any key to run the email simulation...
pause > nul

echo.
echo Running email simulation (60 emails)...
cd ..\backend\scripts
python simulate.py --file ..\..\email-data-advanced.json --speed 1

echo.
echo ============================================
echo Simulation Complete!
echo ============================================
echo.
echo Open http://localhost:3000 in your browser
echo.
echo Press any key to exit...
pause > nul
