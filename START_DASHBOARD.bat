@echo off
REM Start the Streamlit Dashboard
REM This batch file uses Python 3.13 which has all required packages

cd /d "%~dp0"

echo.
echo ========================================
echo Starting European Internet Use Dashboard
echo ========================================
echo.
echo Opening at: http://localhost:8501
echo Press Ctrl+C to stop the server
echo.

python -m streamlit run main.py

pause
