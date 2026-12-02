# Setup Instructions

## Installation

Due to network connectivity issues, please install dependencies manually:

### Option 1: Using Virtual Environment (Recommended)

```bash
cd er_decision_support

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # On macOS/Linux
# or
venv\Scripts\activate  # On Windows

# Install dependencies
pip install -r requirements.txt

# Run the app
streamlit run app.py
```

### Option 2: Using System Python (if packages already installed)

```bash
cd er_decision_support
streamlit run app.py
```

### Option 3: Using the Launch Script

```bash
cd er_decision_support
./run_app.sh
```

## Required Packages

- streamlit
- pandas
- numpy
- plotly
- networkx
- pyvis
- scikit-learn
- xgboost
- seaborn
- scipy

## Accessing the App

Once running, the app will be available at:
- **Local URL**: http://localhost:8501
- **Network URL**: (shown in terminal)

## Troubleshooting

If you encounter import errors:
1. Make sure all dependencies are installed: `pip list`
2. Check Python version: `python --version` (should be 3.9+)
3. Try reinstalling: `pip install --upgrade -r requirements.txt`
