@echo off
chcp 65001 >nul
title SafeAgent Demo
echo ============================================
echo   SafeAgent - Secure Agent Runtime
echo   Demo Launcher
echo ============================================
echo.

cd /d D:\Code\agent-project

echo [1/2] Checking environment...
if not exist ".venv\Scripts\python.exe" (
    echo ERROR: .venv not found
    echo Run: python -m venv .venv
    pause
    exit /b 1
)

if not exist ".env" (
    echo ERROR: .env not found, check DEEPSEEK_API_KEY
    pause
    exit /b 1
)

echo [2/2] Starting Web UI...
echo.
echo ============================================
echo   Open browser: http://127.0.0.1:5000
echo   Press Ctrl+C to stop
echo ============================================
echo.

start http://127.0.0.1:5000

.venv\Scripts\python.exe web_app.py

pause
