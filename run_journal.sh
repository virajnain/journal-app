#!/bin/bash

# Navigate to the folder where the script is
cd "$(dirname "$0")"

# Activate virtual environment
source venv/bin/activate

# Optional: open browser automatically after 1 second

# Run Flask app
python app.py