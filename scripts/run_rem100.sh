#!/bin/bash
# Quick script to import REM100 assignments to Google Calendar (Flamingo)

cd "$(dirname "$0")/.." || exit

echo "📅 Importing REM100 assignments to Google Calendar (Flamingo)"
echo "=============================================================="
echo ""

python3 calendar_automation.py csv/REM100-assignments.csv --color-id 4

