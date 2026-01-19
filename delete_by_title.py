#!/usr/bin/env python3
"""
Simple script to delete events by exact title match from CSV.
This is more lenient - it just matches titles, not times.
"""

import sys
from calendar_automation import CalendarAutomation
from datetime import datetime, timedelta

def main():
    if len(sys.argv) < 2:
        print("Usage: python3 delete_by_title.py <csv_file>")
        print("Example: python3 delete_by_title.py CMPT404-assignments.csv")
        sys.exit(1)
    
    csv_file = sys.argv[1]
    
    automation = CalendarAutomation()
    automation.authenticate()
    
    # Parse CSV
    assignments = automation.parse_csv(csv_file)
    print(f"\n📖 Found {len(assignments)} assignments in CSV")
    
    print(f"\n🔍 Searching for events to delete...")
    deleted = 0
    not_found = 0
    
    # Search in a wide date range (next 6 months)
    now = datetime.utcnow()
    time_min = now.isoformat() + 'Z'
    time_max = (now + timedelta(days=180)).isoformat() + 'Z'
    
    for i, assignment in enumerate(assignments, 1):
        summary = assignment['summary']
        print(f"  [{i}/{len(assignments)}] Searching for: {summary[:50]}...", end=' ')
        
        try:
            # Search for events with matching title
            events_result = automation.service.events().list(
                calendarId='primary',
                timeMin=time_min,
                timeMax=time_max,
                q=summary,
                singleEvents=True,
                orderBy='startTime'
            ).execute()
            
            events = events_result.get('items', [])
            
            # Filter for exact title match OR partial match (in case of slight differences)
            matching_events = []
            for e in events:
                event_summary = e.get('summary', '').strip()
                if event_summary == summary.strip() or summary.strip() in event_summary:
                    matching_events.append(e)
            
            if matching_events:
                # Delete all matching events (in case there are duplicates)
                for event in matching_events:
                    try:
                        # Show what we're deleting
                        start = event.get('start', {})
                        end = event.get('end', {})
                        if 'dateTime' in start:
                            start_str = start['dateTime']
                            end_str = end.get('dateTime', '')
                            print(f"✓ Found: {start_str} to {end_str}", end=' ')
                        
                        automation.service.events().delete(
                            calendarId='primary',
                            eventId=event['id']
                        ).execute()
                        deleted += 1
                        print("✓ Deleted")
                    except Exception as e:
                        print(f"✗ Error deleting: {e}")
                        not_found += 1
                        break
            else:
                print(f"○ Not found")
                not_found += 1
                
        except Exception as e:
            print(f"✗ Error: {e}")
            not_found += 1
    
    print(f"\n✅ Summary: {deleted} events deleted, {not_found} not found")

if __name__ == '__main__':
    main()

