#!/bin/bash
set -e

echo "=== KDSH 2026 Submission Pipeline ==="

# 1. Check Python Version
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Detected Python: $python_version"

# 2. Check Dataset
if [ ! -d "dataset" ]; then
    echo "Error: 'dataset' directory not found. Please run 'python setup_data.py' first."
    exit 1
fi

# 3. Check .env
if [ ! -f ".env" ]; then
    echo "Error: .env file missing. Please copy .env.example and set API keys."
    exit 1
fi

# 4. Run Inference
echo "Running Inference..."
python3 main.py --data_dir dataset/test --output_file results.csv --limit 10

# 5. Validate Output
if [ ! -f "results.csv" ]; then
    echo "Failure: results.csv was not created."
    exit 1
fi
echo "Success: results.csv created."

# 6. Create Zip
echo "Creating Submission ZIP..."
zip -r TEAMNAME_KDSH_2026.zip main.py processing.py agents.py data_loader.py config.py requirements.txt README.md Dockerfile results.csv report.pdf

echo "Submission Package Created: TEAMNAME_KDSH_2026.zip"
