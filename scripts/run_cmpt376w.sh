#!/bin/bash
# Quick script to import CMPT376W assignments with yellow color

cd "$(dirname "$0")/.." || exit

echo "📅 Importing CMPT376W assignments to Google Calendar (Yellow)"
echo "=============================================================="
echo ""

python3 calendar_automation.py csv/CMPT376W-assignments.csv --color-id 5

