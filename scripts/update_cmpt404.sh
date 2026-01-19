#!/bin/bash
# Delete old events and recreate with new 2-hour times

cd "$(dirname "$0")/.." || exit

echo "🔄 Updating CMPT404 events (deleting old, creating new)"
echo "======================================================="
echo ""

python3 calendar_automation.py csv/CMPT404-assignments.csv --color-id 1 --delete-old

