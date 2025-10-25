# Predicting YouTube Video Views

This project predicts the popularity of YouTube videos based on their titles. The number of views is used as a measure for predicting popularity.

## Project Organization

```
├── data/                      # Dataset files
│   └── USvideos.csv          # YouTube trending videos dataset
├── docs/                      # Documentation files
│   ├── README.md             # Main project documentation
│   ├── USAGE.md              # Usage instructions
│   ├── WEB_APP_README.md     # Web application documentation
│   └── SUBMISSION_README.md  # Submission documentation
├── notebooks/                 # Jupyter notebooks
│   └── YouTube Trending Videos Analysis.ipynb
├── scripts/                   # Standalone scripts for analysis
│   ├── Views by title.py     # Main prediction script using titles (NLTK-based)
│   ├── views.py              # Alternative script using descriptions
│   ├── analysis_summary.py   # Comprehensive analysis with feature engineering
│   ├── analytics_demo.py     # Analytics demo script
│   ├── bulk_predict_demo.py  # Bulk prediction demo script
│   └── create_sample_data.py # Script to generate sample dataset
├── web_app/                   # Web application files
│   ├── app.py                # Flask web application
│   ├── test_api.py           # API testing script
│   └── templates/            # HTML templates
│       └── index.html        # Main web page
├── requirements.txt           # Python dependencies
├── run_app.sh                # Script to run the web application (Linux/Mac)
├── run_app.bat               # Script to run the web application (Windows)
├── Dockerfile                # Docker configuration
├── docker-compose.yml        # Docker Compose configuration
└── README.md                 # This file
```

## Getting Started

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. For web application:
   ```bash
   cd web_app
   python app.py
   ```

3. For standalone scripts:
   ```bash
   cd scripts
   python analysis_summary.py
   ```

## Directory Descriptions

- **data/**: Contains the dataset used for training and testing the models
- **docs/**: Project documentation explaining usage, implementation, and submission details
- **scripts/**: Standalone Python scripts for various analysis tasks
- **web_app/**: Flask web application for interactive predictions

## Requirements

- Python 3.7+
- See [requirements.txt](requirements.txt) for Python package dependencies

For detailed usage instructions, please refer to [docs/USAGE.md](docs/USAGE.md).