#!/bin/bash
# Quick script to import CMPT412 assignments to Google Calendar (Blueberry)

cd "$(dirname "$0")/.." || exit

echo "📅 Importing CMPT412 assignments to Google Calendar (Blueberry)"
echo "================================================================="
echo ""

python3 calendar_automation.py csv/CMPT412-assignments.csv --color-id 9

