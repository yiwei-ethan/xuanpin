@echo off
echo ========================================
echo Starting Cross-Border Product Selection Agent
echo ========================================
echo.

REM Activate virtual environment
call .venv\Scripts\activate.bat

REM Check if activation was successful
if errorlevel 1 (
    echo Error: Failed to activate virtual environment
    echo Please run setup.bat first to create the environment
    pause
    exit /b 1
)

REM Start Streamlit app
echo Starting web interface...
echo Access the application at: http://localhost:8501
echo.
echo Press Ctrl+C to stop the server
echo.

streamlit run app.py

pause
