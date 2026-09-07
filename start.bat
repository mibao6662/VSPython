@echo off
cd /d "%~dp0"

echo [TCM Platform] Killing old processes...
taskkill /F /IM python.exe 2>nul
taskkill /F /IM node.exe 2>nul
timeout /t 2 /nobreak >nul

echo [TCM Platform] Starting backend...
start "TCM-Backend" cmd /k "cd /d %~dp0backend && python -m uvicorn main:app --port 9005"

echo [TCM Platform] Starting frontend...
start "TCM-Frontend" cmd /k "cd /d %~dp0frontend && npx vite --port 5173"

echo [TCM Platform] Opening browser in 5 seconds...
timeout /t 5 /nobreak >nul
start http://localhost:5173
