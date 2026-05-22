#!/bin/bash
# Move to the project workspace directory
cd "$(dirname "$0")"

echo "============================================="
echo "💼 STARTING YOUR CAREER CRM & PROGRESS TRACKER"
echo "============================================="

# Activate virtual environment
if [ -d ".venv" ]; then
    echo "⚡ Activating Python Virtual Environment..."
    source .venv/bin/activate
else
    echo "❌ Error: Virtual environment .venv not found!"
    read -p "Press Enter to exit..."
    exit 1
fi

# Run Streamlit Web App
echo "🚀 Booting up the local dashboard server..."
streamlit run private_crm/app.py

# Keep terminal open if the server crashes
read -p "Press Enter to exit..."
