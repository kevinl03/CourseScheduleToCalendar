#!/bin/bash
# Quick script to import CMPT404 assignments to Google Calendar (Lavender)

cd "$(dirname "$0")/.." || exit

echo "📅 Importing CMPT404 assignments to Google Calendar (Lavender)"
echo "=============================================================="
echo ""

python3 calendar_automation.py csv/CMPT404-assignments.csv --color-id 1

