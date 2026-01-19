#!/usr/bin/env python3
"""
Helper script to create a CSV template for assignments.
This makes it easier to prepare your assignment data.
"""

import csv
from datetime import datetime, timedelta

def create_template_csv(output_file: str = "csv/assignments.csv"):
    """
    Create a CSV template file with example data.
    
    Args:
        output_file: Path to output CSV file
    """
    # Example assignments - modify these with your actual assignments
    assignments = [
        {
            'Subject': 'CMPT 419 Assignment 1 due',
            'Start Date': '2026-01-25',
            'Start Time': '23:55:00',
            'End Date': '2026-01-26',
            'End Time': '00:10:00',
            'All Day Event': 'False',
            'Description': 'Submit on Canvas.',
            'Location': 'Online'
        },
        {
            'Subject': 'CMPT 412 Midterm',
            'Start Date': '2026-02-15',
            'Start Time': '13:30:00',
            'End Date': '2026-02-15',
            'End Time': '15:00:00',
            'All Day Event': 'False',
            'Description': 'In-class exam.',
            'Location': 'Room 123'
        },
        {
            'Subject': 'CMPT 300 Project Proposal',
            'Start Date': '2026-02-20',
            'Start Time': '23:59:00',
            'End Date': '2026-02-21',
            'End Time': '00:00:00',
            'All Day Event': 'False',
            'Description': 'Submit project proposal document.',
            'Location': 'Canvas'
        },
    ]
    
    # CSV headers (must match Google Calendar import format)
    fieldnames = [
        'Subject',
        'Start Date',
        'Start Time',
        'End Date',
        'End Time',
        'All Day Event',
        'Description',
        'Location'
    ]
    
    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(assignments)
    
    print(f"✓ Created CSV template: {output_file}")
    print(f"  Edit this file with your assignments, then run:")
    print(f"  python calendar_automation.py {output_file}")


if __name__ == '__main__':
    import sys
    output_file = sys.argv[1] if len(sys.argv) > 1 else "assignments.csv"
    create_template_csv(output_file)

