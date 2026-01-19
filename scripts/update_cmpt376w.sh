#!/bin/bash
# Delete old events and recreate with new 2-hour times

cd "$(dirname "$0")/.." || exit

echo "🔄 Updating CMPT376W events (deleting old, creating new)"
echo "=========================================================="
echo ""

python3 calendar_automation.py csv/CMPT376W-assignments.csv --color-id 5 --delete-old

