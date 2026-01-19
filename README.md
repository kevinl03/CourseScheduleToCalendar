# Automated Assignment Calendar Creator

Automatically create Google Calendar events from your assignment syllabus or CSV data. This tool helps you stay organized by importing all your assignment due dates, exams, and deadlines into Google Calendar with a single command.

[![Calendar Automation](https://github.com/user-attachments/assets/eb7f7ecc-c4c5-4c7a-9802-af6c07db7d8f)](https://lh3.googleusercontent.com/gg-dl/ABS2GSngDhjoyGe4fb5BrotKR2lZqrUOs8XfrxRybCTD6EaeZvYlqmbvddxOqHQvAZq6R9UJWSVA-RqVar7KrfyCVyI0_kCP3xnhBX8a6CsniZ3JshELs72XowQY7dndCr4_Eb4glk1dG4qhufqXyVTXT2UQR2qITV8lp5-XBQSDYG9x6NeUxw=s1024-rj)

## Features

- **Automated Calendar Events**: Create Google Calendar events from CSV data
- **CSV Import**: Use Google Sheets or Excel to prepare your assignment data
- **Flexible Date Formats**: Supports multiple date/time formats
- **Easy Setup**: Simple authentication flow with Google Calendar API
- **All-Day Events**: Support for both timed and all-day events

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Up Google Calendar API

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project (or select an existing one)
3. Enable the **Google Calendar API**:
   - Navigate to "APIs & Services" → "Library"
   - Search for "Google Calendar API"
   - Click "Enable"
4. Create OAuth 2.0 credentials:
   - Go to "APIs & Services" → "Credentials"
   - Click "Create Credentials" → "OAuth client ID"
   - Choose "Desktop app" as the application type
   - Download the credentials JSON file
   - Rename it to `credentials.json` and place it in this directory

### 3. Prepare Your Assignment Data

You have two options:

#### Option A: Use the Template Script

```bash
python create_csv_template.py my_assignments.csv
```

Then edit `my_assignments.csv` with your actual assignments.

#### Option B: Create CSV Manually

Create a CSV file with these exact headers:

```csv
Subject,Start Date,Start Time,End Date,End Time,All Day Event,Description,Location
```

**Example row:**
```csv
CMPT 419 Assignment 1 due,2026-01-25,23:55:00,2026-01-26,00:10:00,False,Submit on Canvas.,Online
```

**Date/Time Formats Supported:**
- Dates: `2026-01-25`, `1/25/2026`, `25/1/2026`
- Times: `23:55:00`, `11:55 PM`, `23:55`

**For All-Day Events:**
- Set `All Day Event` to `True`
- Leave `Start Time` and `End Time` empty
- Only `Start Date` and `End Date` are required

### 4. Run the Automation

```bash
python calendar_automation.py my_assignments.csv
```

On first run, you'll be asked to authenticate with Google. A browser window will open for you to sign in and grant permissions.

### 5. Verify Events

Check your Google Calendar - all events should now be created!

## Usage Examples

### Basic Usage

```bash
python calendar_automation.py assignments.csv
```

### Custom Calendar

To add events to a specific calendar (not your primary calendar):

```bash
python calendar_automation.py assignments.csv --calendar-id "your-calendar-id@group.calendar.google.com"
```

### Custom Timezone

```bash
python calendar_automation.py assignments.csv --timezone "America/New_York"
```

### Custom Credentials Location

```bash
python calendar_automation.py assignments.csv --credentials /path/to/credentials.json
```

## CSV Format Details

| Column | Required | Description | Example |
|--------|----------|-------------|---------|
| Subject | ✅ Yes | Event title/assignment name | "CMPT 419 Assignment 1 due" |
| Start Date | ✅ Yes | Assignment due date | "2026-01-25" |
| Start Time | ⚠️ Conditional | Due time (required if not all-day) | "23:55:00" |
| End Date | ❌ No | End date (defaults to start date) | "2026-01-26" |
| End Time | ⚠️ Conditional | End time (required if not all-day) | "00:10:00" |
| All Day Event | ❌ No | "True" or "False" (default: False) | "False" |
| Description | ❌ No | Additional notes | "Submit on Canvas." |
| Location | ❌ No | Where to submit/location | "Online" |

## Workflow Tips

### From Syllabus to Calendar

1. **Extract from Syllabus**: Copy assignment dates from your course syllabus
2. **Create CSV**: Use Google Sheets or Excel to organize the data
3. **Format Data**: Ensure dates and times are in a supported format
4. **Run Script**: Execute the automation script
5. **Review**: Check your calendar to verify events were created correctly

### Using Google Sheets

1. Create a new Google Sheet
2. Add the CSV headers (Subject, Start Date, etc.)
3. Fill in your assignments
4. Download as CSV: File → Download → Comma Separated Values (.csv)
5. Run the script with the downloaded CSV

## Troubleshooting

### "Credentials file not found"
- Make sure `credentials.json` is in the same directory as the script
- Verify you downloaded the OAuth 2.0 credentials from Google Cloud Console

### "Could not parse date/time"
- Check your date/time formats match the supported formats
- For dates, use formats like `2026-01-25` or `1/25/2026`
- For times, use formats like `23:55:00` or `11:55 PM`

### "Permission denied" or Authentication Errors
- Delete `token.json` and run again to re-authenticate
- Make sure you've enabled Google Calendar API in Google Cloud Console
- Verify your OAuth consent screen is configured

### Events Not Appearing
- Check which calendar you're using (default is "primary")
- Verify the calendar ID if using a custom calendar
- Check the script output for any error messages

## Advanced: Canvas Integration (Future)

To automatically submit assignments to Canvas, you would need:
1. Canvas API access token
2. Canvas course ID
3. Assignment ID mapping

This can be added as an extension to this script. Let me know if you'd like this feature!

## Files

- `calendar_automation.py` - Main automation script
- `create_csv_template.py` - Helper to create CSV templates
- `example_assignments.csv` - Example CSV file
- `requirements.txt` - Python dependencies
- `README.md` - This file

## License

Free to use and modify for your personal needs.

## Support

If you encounter issues:
1. Check the error messages in the terminal
2. Verify your CSV format matches the expected structure
3. Ensure Google Calendar API is enabled and credentials are correct
4. Try deleting `token.json` to re-authenticate

