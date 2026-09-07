@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo.
echo   🏥 中医药智能问诊平台
echo   ========================
echo.
echo   正在启动后端服务（端口 8000）...
python -m uvicorn main:app --reload --port 8000
pause
