#!/usr/bin/env python3
"""
Script to delete old calendar events (23:29-23:59) before updating to new times.
"""

import sys
from calendar_automation import CalendarAutomation

def main():
    if len(sys.argv) < 2:
        print("Usage: python3 delete_old_events.py <csv_file>")
        print("Example: python3 delete_old_events.py CMPT376W-assignments.csv")
        sys.exit(1)
    
    csv_file = sys.argv[1]
    
    automation = CalendarAutomation()
    
    try:
        automation.authenticate()
        automation.delete_old_events(csv_file)
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user")
    except Exception as e:
        print(f"\n✗ Error: {e}")
        return 1
    
    return 0

if __name__ == '__main__':
    exit(main())

