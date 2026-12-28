@echo off
title Paattum Kathayum
cd /d "%~dp0"
if not exist .venv\Scripts\streamlit.exe (
  echo First run: installing everything. This takes 2-4 minutes, please wait...
  if not exist .venv python -m venv .venv
  if errorlevel 1 ( echo Python was not found. Install Python 3.10+ from python.org and tick "Add to PATH". & pause & exit /b 1 )
  call .venv\Scripts\activate
  pip install -r requirements.txt
  if errorlevel 1 ( echo Install failed. Check your internet connection. & pause & exit /b 1 )
) else (
  call .venv\Scripts\activate
)
echo.
echo Starting the app. Your browser will open at http://localhost:8501
echo (Keep this window open. Press Ctrl+C to stop.)
streamlit run app.py
pause
