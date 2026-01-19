#!/usr/bin/env python3
"""
Automated Assignment Calendar Event Creator
Parses assignment data from CSV and creates Google Calendar events.
"""

import os
import csv
import json
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# If modifying these scopes, delete the file token.json.
SCOPES = ['https://www.googleapis.com/auth/calendar']

class CalendarAutomation:
    def __init__(self, credentials_file: str = "credentials/credentials.json", token_file: str = "credentials/token.json"):
        """
        Initialize the Calendar Automation system.
        
        Args:
            credentials_file: Path to Google OAuth credentials JSON file
            token_file: Path to store/load OAuth token
        """
        self.credentials_file = credentials_file
        self.token_file = token_file
        self.service = None
        
    def authenticate(self) -> None:
        """Authenticate with Google Calendar API."""
        creds = None
        
        # The file token.json stores the user's access and refresh tokens.
        if os.path.exists(self.token_file):
            creds = Credentials.from_authorized_user_file(self.token_file, SCOPES)
        
        # If there are no (valid) credentials available, let the user log in.
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                # Try to find credentials file (check for default name or client_secret pattern)
                if not os.path.exists(self.credentials_file):
                    # Look for client_secret files or credential.json (singular)
                    import glob
                    client_secret_files = glob.glob("client_secret_*.json")
                    credential_singular = "credential.json"  # common typo/alternative name
                    
                    if client_secret_files:
                        self.credentials_file = client_secret_files[0]
                        print(f"ℹ️  Using credentials file: {self.credentials_file}")
                    elif os.path.exists(credential_singular):
                        self.credentials_file = credential_singular
                        print(f"ℹ️  Using credentials file: {self.credentials_file}")
                    else:
                        raise FileNotFoundError(
                            f"Credentials file '{self.credentials_file}' not found. "
                            "Please download it from Google Cloud Console and rename it to 'credentials.json'."
                        )
                flow = InstalledAppFlow.from_client_secrets_file(
                    self.credentials_file, SCOPES)
                creds = flow.run_local_server(port=0)
            
            # Save the credentials for the next run
            with open(self.token_file, 'w') as token:
                token.write(creds.to_json())
        
        self.service = build('calendar', 'v3', credentials=creds)
        print("✓ Successfully authenticated with Google Calendar")
    
    def parse_csv(self, csv_file: str) -> List[Dict]:
        """
        Parse assignment data from CSV file.
        
        Expected CSV format:
        Subject, Start Date, Start Time, End Date, End Time, All Day Event, Description, Location
        
        Returns:
            List of dictionaries with assignment data
        """
        assignments = []
        
        if not os.path.exists(csv_file):
            raise FileNotFoundError(f"CSV file '{csv_file}' not found.")
        
        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                # Clean up the row data
                assignment = {
                    'summary': row.get('Subject', '').strip(),
                    'description': row.get('Description', '').strip(),
                    'location': row.get('Location', '').strip(),
                    'all_day': row.get('All Day Event', 'False').strip().lower() == 'true',
                    'start_date': row.get('Start Date', '').strip(),
                    'start_time': row.get('Start Time', '').strip(),
                    'end_date': row.get('End Date', '').strip(),
                    'end_time': row.get('End Time', '').strip(),
                }
                
                # Skip empty rows
                if not assignment['summary']:
                    continue
                
                assignments.append(assignment)
        
        return assignments
    
    def format_datetime(self, date_str: str, time_str: str, is_all_day: bool = False) -> str:
        """
        Format date and time strings into ISO 8601 format for Google Calendar.
        
        Args:
            date_str: Date string (e.g., "2026-01-25" or "1/25/2026")
            time_str: Time string (e.g., "23:55:00" or "11:55 PM")
            is_all_day: Whether this is an all-day event
            
        Returns:
            ISO 8601 formatted datetime string
        """
        if is_all_day:
            # For all-day events, return just the date
            try:
                # Try parsing various date formats including "Mon Jan 12, 2026"
                for fmt in ['%a %b %d, %Y', '%A %B %d, %Y', '%Y-%m-%d', '%m/%d/%Y', '%d/%m/%Y', '%Y/%m/%d', '%b %d, %Y', '%B %d, %Y']:
                    try:
                        dt = datetime.strptime(date_str, fmt)
                        return dt.strftime('%Y-%m-%d')
                    except ValueError:
                        continue
                raise ValueError(f"Could not parse date: {date_str}")
            except Exception as e:
                raise ValueError(f"Error parsing date '{date_str}': {e}")
        
        # Parse date
        date_obj = None
        # Try various date formats including "Mon Jan 12, 2026"
        for fmt in ['%a %b %d, %Y', '%A %B %d, %Y', '%Y-%m-%d', '%m/%d/%Y', '%d/%m/%Y', '%Y/%m/%d', '%b %d, %Y', '%B %d, %Y']:
            try:
                date_obj = datetime.strptime(date_str, fmt)
                break
            except ValueError:
                continue
        
        if date_obj is None:
            raise ValueError(f"Could not parse date: {date_str}")
        
        # Parse time if provided
        if time_str:
            time_obj = None
            # Try various time formats including "10:30am", "11:59pm"
            for fmt in ['%H:%M:%S', '%H:%M', '%I:%M %p', '%I:%M:%S %p', '%I:%M%p', '%I:%M:%S%p']:
                try:
                    time_obj = datetime.strptime(time_str, fmt).time()
                    break
                except ValueError:
                    continue
            
            if time_obj is None:
                raise ValueError(f"Could not parse time: {time_str}")
            
            # Combine date and time
            dt = datetime.combine(date_obj.date(), time_obj)
        else:
            dt = date_obj
        
        return dt.strftime('%Y-%m-%dT%H:%M:%S')
    
    def create_event(self, assignment: Dict, calendar_id: str = 'primary', timezone: str = 'America/Vancouver', color_id: Optional[str] = None) -> Optional[Dict]:
        """
        Create a Google Calendar event from assignment data.
        
        Args:
            assignment: Dictionary with assignment data
            calendar_id: Google Calendar ID (default: 'primary')
            timezone: Timezone for the event
            color_id: Color ID for the event (1-11, where 5 is yellow)
            
        Returns:
            Created event dictionary or None if creation failed
        """
        try:
            # Format start datetime
            start_dt = self.format_datetime(
                assignment['start_date'],
                assignment['start_time'],
                assignment['all_day']
            )
            
            # Format end datetime (use end_date/end_time if provided, otherwise add 1 hour)
            if assignment['end_date']:
                end_dt = self.format_datetime(
                    assignment['end_date'],
                    assignment['end_time'] or assignment['start_time'],
                    assignment['all_day']
                )
            else:
                # Default: 1 hour after start, or next day for all-day events
                if assignment['all_day']:
                    start_obj = datetime.strptime(start_dt, '%Y-%m-%d')
                    end_obj = start_obj + timedelta(days=1)
                    end_dt = end_obj.strftime('%Y-%m-%d')
                else:
                    start_obj = datetime.strptime(start_dt, '%Y-%m-%dT%H:%M:%S')
                    end_obj = start_obj + timedelta(hours=1)
                    end_dt = end_obj.strftime('%Y-%m-%dT%H:%M:%S')
            
            # Build event object
            event = {
                'summary': assignment['summary'],
                'description': assignment['description'],
                'location': assignment['location'],
            }
            
            # Add color if specified (5 = yellow)
            if color_id:
                event['colorId'] = color_id
            
            if assignment['all_day']:
                event['start'] = {'date': start_dt, 'timeZone': timezone}
                event['end'] = {'date': end_dt, 'timeZone': timezone}
            else:
                event['start'] = {'dateTime': start_dt, 'timeZone': timezone}
                event['end'] = {'dateTime': end_dt, 'timeZone': timezone}
            
            # Insert event
            created_event = self.service.events().insert(
                calendarId=calendar_id,
                body=event
            ).execute()
            
            return created_event
            
        except Exception as e:
            print(f"✗ Error creating event '{assignment.get('summary', 'Unknown')}': {e}")
            return None
    
    def import_assignments(self, csv_file: str, calendar_id: str = 'primary', timezone: str = 'America/Vancouver', color_id: Optional[str] = None) -> None:
        """
        Import assignments from CSV and create calendar events.
        
        Args:
            csv_file: Path to CSV file with assignment data
            calendar_id: Google Calendar ID (default: 'primary')
            timezone: Timezone for events
            color_id: Color ID for events (1-11, where 5 is yellow)
        """
        if not self.service:
            raise RuntimeError("Not authenticated. Call authenticate() first.")
        
        print(f"\n📖 Reading assignments from '{csv_file}'...")
        assignments = self.parse_csv(csv_file)
        print(f"✓ Found {len(assignments)} assignments")
        
        if color_id:
            color_names = {
                '1': 'Lavender', '2': 'Sage', '3': 'Grape', '4': 'Flamingo',
                '5': 'Banana (Yellow)', '6': 'Tangerine', '7': 'Peacock',
                '8': 'Graphite', '9': 'Blueberry', '10': 'Basil', '11': 'Tomato'
            }
            print(f"🎨 Using color: {color_names.get(color_id, 'Unknown')} (ID: {color_id})")
        
        print(f"\n📅 Creating calendar events...")
        created = 0
        failed = 0
        
        for i, assignment in enumerate(assignments, 1):
            print(f"  [{i}/{len(assignments)}] Creating: {assignment['summary']}...", end=' ')
            event = self.create_event(assignment, calendar_id, timezone, color_id)
            
            if event:
                print(f"✓ Created")
                print(f"    Link: {event.get('htmlLink', 'N/A')}")
                created += 1
            else:
                print(f"✗ Failed")
                failed += 1
        
        print(f"\n✅ Summary: {created} events created, {failed} failed")
    
    def delete_old_events(self, csv_file: str, calendar_id: str = 'primary', timezone: str = 'America/Vancouver') -> None:
        """
        Delete old events that match assignments in CSV with old time format (23:29-23:59).
        This is useful when updating event times from 30-min to 2-hour blocks.
        
        Args:
            csv_file: Path to CSV file with assignment data
            calendar_id: Google Calendar ID (default: 'primary')
            timezone: Timezone for events
        """
        if not self.service:
            raise RuntimeError("Not authenticated. Call authenticate() first.")
        
        print(f"\n📖 Reading assignments from '{csv_file}'...")
        assignments = self.parse_csv(csv_file)
        print(f"✓ Found {len(assignments)} assignments")
        
        print(f"\n🔍 Searching for old events to delete...")
        deleted = 0
        not_found = 0
        errors = 0
        
        for i, assignment in enumerate(assignments, 1):
            summary = assignment['summary']
            print(f"  [{i}/{len(assignments)}] Searching for: {summary[:50]}...", end=' ')
            
            try:
                # Search for events with matching summary
                # Look for events in a date range around the assignment date
                start_date = datetime.strptime(assignment['start_date'], '%Y-%m-%d')
                # Use a wider date range and search without timezone conversion
                time_min = start_date.replace(hour=0, minute=0, second=0) - timedelta(days=1)
                time_max = start_date.replace(hour=23, minute=59, second=59) + timedelta(days=1)
                
                # Format for Google Calendar API (RFC3339 format)
                time_min_str = time_min.strftime('%Y-%m-%dT%H:%M:%S') + 'Z'
                time_max_str = time_max.strftime('%Y-%m-%dT%H:%M:%S') + 'Z'
                
                # Try searching with the full summary first
                events_result = self.service.events().list(
                    calendarId=calendar_id,
                    timeMin=time_min_str,
                    timeMax=time_max_str,
                    q=summary,
                    singleEvents=True,
                    orderBy='startTime'
                ).execute()
                
                events = events_result.get('items', [])
                
                # If no results, try searching without query (broader search)
                if not events:
                    events_result = self.service.events().list(
                        calendarId=calendar_id,
                        timeMin=time_min_str,
                        timeMax=time_max_str,
                        singleEvents=True,
                        orderBy='startTime'
                    ).execute()
                    events = events_result.get('items', [])
                    # Filter by summary match
                    events = [e for e in events if summary.lower() in e.get('summary', '').lower()]
                
                # Find events that match the old time pattern (23:29-23:59)
                found_old = False
                for event in events:
                    event_start = event.get('start', {})
                    event_end = event.get('end', {})
                    event_summary = event.get('summary', '')
                    
                    # Check if it's a datetime event (not all-day)
                    if 'dateTime' in event_start:
                        try:
                            # Parse the datetime (handle timezone)
                            start_str = event_start['dateTime']
                            end_str = event_end['dateTime']
                            
                            # Parse datetime - handle timezone by removing it for comparison
                            # Google Calendar returns times in the calendar's timezone
                            if start_str.endswith('Z'):
                                # UTC time
                                start_dt = datetime.fromisoformat(start_str.replace('Z', '+00:00'))
                            else:
                                # Has timezone offset like -08:00 or +00:00
                                start_dt = datetime.fromisoformat(start_str)
                            
                            if end_str.endswith('Z'):
                                end_dt = datetime.fromisoformat(end_str.replace('Z', '+00:00'))
                            else:
                                end_dt = datetime.fromisoformat(end_str)
                            
                            # Convert to naive datetime for comparison (use local time)
                            # The timezone should match your calendar timezone
                            start_dt_naive = start_dt.replace(tzinfo=None) if start_dt.tzinfo else start_dt
                            end_dt_naive = end_dt.replace(tzinfo=None) if end_dt.tzinfo else end_dt
                            
                            # Check if it matches old pattern: starts around 23:29 and ends around 23:59
                            # Also check if summary matches
                            if (summary.lower() in event_summary.lower() and
                                start_dt_naive.hour == 23 and start_dt_naive.minute >= 28 and start_dt_naive.minute <= 30 and
                                end_dt_naive.hour == 23 and end_dt_naive.minute >= 58):
                                
                                # Delete the event
                                try:
                                    self.service.events().delete(
                                        calendarId=calendar_id,
                                        eventId=event['id']
                                    ).execute()
                                    print(f"✓ Deleted (was {start_dt_naive.strftime('%H:%M')}-{end_dt_naive.strftime('%H:%M')})")
                                    deleted += 1
                                    found_old = True
                                    break
                                except Exception as e:
                                    print(f"✗ Error deleting: {e}")
                                    errors += 1
                                    break
                        except Exception as parse_error:
                            # Skip events we can't parse
                            continue
                
                if not found_old:
                    print(f"○ Not found")
                    not_found += 1
                    
            except Exception as e:
                print(f"✗ Error: {e}")
                import traceback
                traceback.print_exc()
                errors += 1
        
        print(f"\n✅ Summary: {deleted} events deleted, {not_found} not found, {errors} errors")


def main():
    """Main entry point for the script."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Automatically create Google Calendar events from assignment CSV'
    )
    parser.add_argument(
        'csv_file',
        help='Path to CSV file with assignment data'
    )
    parser.add_argument(
        '--credentials',
        default='credentials.json',
        help='Path to Google OAuth credentials file (default: credentials.json)'
    )
    parser.add_argument(
        '--token',
        default='token.json',
        help='Path to OAuth token file (default: token.json)'
    )
    parser.add_argument(
        '--calendar-id',
        default='primary',
        help='Google Calendar ID (default: primary)'
    )
    parser.add_argument(
        '--timezone',
        default='America/Vancouver',
        help='Timezone for events (default: America/Vancouver)'
    )
    parser.add_argument(
        '--color-id',
        default=None,
        help='Color ID for events (1-11, where 5 is yellow) (default: None)'
    )
    parser.add_argument(
        '--delete-old',
        action='store_true',
        help='Delete old events (23:29-23:59) before creating new ones'
    )
    
    args = parser.parse_args()
    
    # Initialize and run
    automation = CalendarAutomation(args.credentials, args.token)
    
    try:
        automation.authenticate()
        
        # Delete old events if requested
        if args.delete_old:
            automation.delete_old_events(
                args.csv_file,
                args.calendar_id,
                args.timezone
            )
            print("\n" + "="*60)
            print("Now creating new events with updated times...")
            print("="*60)
        
        automation.import_assignments(
            args.csv_file,
            args.calendar_id,
            args.timezone,
            args.color_id
        )
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user")
    except Exception as e:
        print(f"\n✗ Error: {e}")
        return 1
    
    return 0


if __name__ == '__main__':
    exit(main())

