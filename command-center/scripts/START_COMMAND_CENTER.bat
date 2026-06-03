@echo off
cd /d "%~dp0\.."

echo ========================================
echo   StealthO Agent Command Center
echo   Starting services...
echo ========================================
echo.

start "Command Center Backend" cmd /c "cd /d "%~dp0\..\backend" && python -m uvicorn src.main:app --host 0.0.0.0 --port 8001 --reload"

timeout /t 3 /nobreak >nul

start "Command Center Frontend" cmd /c "cd /d "%~dp0\..\frontend" && npm run dev"

echo.
echo ========================================
echo   Dashboard: http://localhost:5173
echo   API:       http://localhost:8001
echo   API Docs:  http://localhost:8001/docs
echo ========================================
echo.
echo Press any key to stop services...
pause >nul

taskkill /f /fi "WINDOWTITLE eq Command Center Backend" 2>nul
taskkill /f /fi "WINDOWTITLE eq Command Center Frontend" 2>nul
echo Done.
