@echo off
title YouTube View Predictor Web App

echo YouTube View Predictor Web App
echo ==============================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Python is not installed. Please install Python and try again.
    pause
    exit /b 1
)

echo Checking for required dependencies...

REM Check if pip is installed
pip --version >nul 2>&1
if %errorlevel% neq 0 (
    echo pip is not installed. Please install pip and try again.
    pause
    exit /b 1
)

REM Install required packages if not already installed
echo Installing required packages...
pip install -r requirements.txt

REM Download NLTK data if not already downloaded
echo Downloading NLTK data...
python -c "import ssl; ssl._create_default_https_context = ssl._create_unverified_context; import nltk; nltk.download('punkt'); nltk.download('punkt_tab'); nltk.download('stopwords')"

REM Run the web application
echo Starting the web application...
echo The application will be available at http://localhost:5001
echo.
echo Press Ctrl+C to stop the application
echo.
python web_app/app.py

pause