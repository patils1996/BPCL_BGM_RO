@echo off
title BPCL Belgaum Territory Dealer Portal
cd /d "%~dp0"

echo ================================================================
echo           BHARAT PETROLEUM CORPORATION LIMITED
echo             Belgaum Territory Dealer Portal
echo ================================================================
echo.
echo Starting application server...
echo.

where python >nul 2>nul
if %errorlevel% neq 0 (
    echo [WARNING] Python was not found in PATH.
    echo Opening standalone offline portal in your default browser...
    start "" "dealer_directory.html"
    pause
    exit /b
)

python app.py
if %errorlevel% neq 0 (
    echo.
    echo Server stopped or encountered an issue.
    echo Opening standalone offline portal as fallback...
    start "" "dealer_directory.html"
    pause
)
