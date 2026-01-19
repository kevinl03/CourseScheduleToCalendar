#!/usr/bin/env python3
"""
Debug script to list events in your calendar to see what's actually there.
"""

from calendar_automation import CalendarAutomation
from datetime import datetime, timedelta

def main():
    automation = CalendarAutomation()
    automation.authenticate()
    
    # List events for the next few months
    now = datetime.utcnow()
    time_min = now.isoformat() + 'Z'
    time_max = (now + timedelta(days=180)).isoformat() + 'Z'
    
    print(f"\n📅 Listing events from {now.strftime('%Y-%m-%d')} to {(now + timedelta(days=180)).strftime('%Y-%m-%d')}...")
    print("="*70)
    
    events_result = automation.service.events().list(
        calendarId='primary',
        timeMin=time_min,
        timeMax=time_max,
        singleEvents=True,
        orderBy='startTime',
        maxResults=100
    ).execute()
    
    events = events_result.get('items', [])
    
    print(f"Found {len(events)} events:\n")
    
    for event in events:
        summary = event.get('summary', 'No title')
        start = event.get('start', {})
        
        if 'dateTime' in start:
            start_str = start['dateTime']
            try:
                dt = datetime.fromisoformat(start_str.replace('Z', '+00:00'))
                print(f"  {dt.strftime('%Y-%m-%d %H:%M')} - {summary}")
            except:
                print(f"  {start_str} - {summary}")
        elif 'date' in start:
            print(f"  {start['date']} (all day) - {summary}")
    
    # Filter for CMPT404 events
    cmpt404_events = [e for e in events if 'CMPT404' in e.get('summary', '')]
    if cmpt404_events:
        print(f"\n\n🎯 CMPT404 Events ({len(cmpt404_events)}):")
        print("="*70)
        for event in cmpt404_events:
            summary = event.get('summary', '')
            start = event.get('start', {})
            end = event.get('end', {})
            
            if 'dateTime' in start:
                start_str = start['dateTime']
                end_str = end.get('dateTime', '')
                try:
                    start_dt = datetime.fromisoformat(start_str.replace('Z', '+00:00'))
                    end_dt = datetime.fromisoformat(end_str.replace('Z', '+00:00')) if end_str else None
                    time_info = f"{start_dt.strftime('%Y-%m-%d %H:%M')}"
                    if end_dt:
                        time_info += f" to {end_dt.strftime('%H:%M')}"
                    print(f"  {time_info} - {summary}")
                    print(f"    ID: {event.get('id', 'N/A')}")
                except Exception as e:
                    print(f"  {start_str} - {summary} (parse error: {e})")

if __name__ == '__main__':
    main()

