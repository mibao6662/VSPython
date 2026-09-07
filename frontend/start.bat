@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo.
echo   🏥 中医药智能问诊平台 · 前端
echo   ============================
echo.
echo   启动开发服务器...
start "" http://localhost:5173
npm run dev
pause
