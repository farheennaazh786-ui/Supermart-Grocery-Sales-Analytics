@echo off
setlocal
cd /d "%~dp0"
title Supermart Grocery Sales Dashboard

echo ================================================
echo   SUPERMART GROCERY SALES ANALYTICS PROJECT
echo ================================================
echo.

where py >nul 2>nul
if %errorlevel%==0 (
    set "PY=py -3"
) else (
    where python >nul 2>nul
    if errorlevel 1 (
        echo Python was not found. Install Python 3.10 or newer from https://www.python.org/downloads/
        echo During installation, select "Add Python to PATH".
        pause
        exit /b 1
    )
    set "PY=python"
)

echo Checking Python...
%PY% --version
if errorlevel 1 (
    echo Could not start Python. Install Python 3.10 or newer and try again.
    pause
    exit /b 1
)

echo.
echo Installing project libraries. Internet is required for first-time setup...
%PY% -m pip install --upgrade pip
%PY% -m pip install -r requirements.txt
if errorlevel 1 (
    echo.
    echo Library installation failed. Check internet access, then run this file again.
    pause
    exit /b 1
)

echo.
echo Starting dashboard. Keep this window open while using the project.
%PY% -m streamlit run app.py
if errorlevel 1 (
    echo.
    echo Dashboard stopped with an error. Please share a screenshot of this window.
    pause
)
endlocal
