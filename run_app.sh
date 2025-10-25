#!/bin/bash

# YouTube View Predictor Web App - Run Script

echo "YouTube View Predictor Web App"
echo "=============================="
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null
then
    echo "Python3 is not installed. Please install Python3 and try again."
    exit 1
fi

echo "Checking for required dependencies..."

# Check if pip is installed
if ! command -v pip3 &> /dev/null
then
    echo "pip3 is not installed. Please install pip3 and try again."
    exit 1
fi

# Install required packages if not already installed
echo "Installing required packages..."
pip3 install -r requirements.txt

# Download NLTK data if not already downloaded
echo "Downloading NLTK data..."
python3 -c "import ssl; ssl._create_default_https_context = ssl._create_unverified_context; import nltk; nltk.download('punkt'); nltk.download('punkt_tab'); nltk.download('stopwords')"

# Run the web application
echo "Starting the web application..."
echo "The application will be available at http://localhost:5001"
echo ""
echo "Press Ctrl+C to stop the application"
echo ""

python3 web_app/app.py